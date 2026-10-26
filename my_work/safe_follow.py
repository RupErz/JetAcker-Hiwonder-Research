#!/usr/bin/env python3
# safe_follow.py — chair following (camera + depth, from chair_track.py)
#                  + lidar safety stop + fixes for the failures seen on 10-26.
#
# What it adds on top of chair_track.py:
#   1. LIDAR STOP : forward speed -> 0 if anything is within STOP_DIST in the
#                   front sector of /scan_raw (front = 180 deg, verified 10-26).
#   2. NO_SCAN    : if no lidar scan arrives for SCAN_TIMEOUT s -> stop (fail-safe).
#   3. Ctrl+C     : sends 5 zero-velocity commands BEFORE exiting
#                   (chair_track.py's Ctrl+C sent none, so the robot kept going).
#   4. NO_IMAGE   : if camera frames stop arriving -> stop.
#   5. Speed cap  : MAX_SPEED (chair_track.py allowed 0.4 m/s).
#   6. Target     : follows the LARGEST chair in view, not "whichever is last".
#   7. CSV log    : ~/my_work/logs/safe_follow_NN.csv, one row per frame.
#   8. NO_DEPTH   : no depth reading on the chair -> hold still. chair_track
#                   treated "no reading" as "too close" and reversed at 0.4 m/s
#                   (verified 10-26: chair_depth_m 0.00, lin_requested -0.400).
#   9. Depth ROI  : median over the middle half of the chair box, not a 10x10 px dot.
#  10. Hold       : last chair detection is kept for HOLD_S, so one missed
#                   frame no longer flips FOLLOW -> NO_CHAIR.
#  11. No reverse : MAX_REVERSE = 0. Too close -> hold still (lidar is blind behind).
#  12. Depth band : backrest (top 10-40% of the chair box), above low obstacles.
#
# Run:            python3 ~/my_work/safe_follow.py
# Follow a person: python3 ~/my_work/safe_follow.py --target person
# Baseline run:   python3 ~/my_work/safe_follow.py --no-lidar
#                 (identical code, lidar check switched off -> fair comparison)
# Needs:          yolo_only.launch.py running; joystick_control stopped.
import csv
import math
import os
import queue
import signal
import sys
import threading
import time

import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from cv_bridge import CvBridge
from std_srvs.srv import Trigger
from sensor_msgs.msg import Image, LaserScan
from geometry_msgs.msg import Twist
from interfaces.msg import ObjectsInfo
import sdk.pid as pid
from sdk import common

# ---- settings (all in one place so they are easy to explain) ----
STOP_DIST = 0.40      # m   lidar stop distance
FRONT_DEG = 180.0     # deg lidar angle that points forward (hand test 10-26)
FRONT_HALF = 30.0     # deg half-width of the front sector (+/-30 deg)
MAX_SPEED = 0.20      # m/s forward cap
MAX_REVERSE = 0.0     # m/s reverse disabled: lidar can't see behind the robot (10-25), so reversing is blind
SCAN_TIMEOUT = 0.5    # s   no lidar for this long -> stop
TARGET = 'chair'      # YOLO class to follow (override: --target person)
FOLLOW_CM = 150       # cm  distance to keep from the chair (same as chair_track)
WHEELBASE = 0.216     # m   from odom_publisher_node.py
HOLD_S = 0.3          # s   keep using the last chair detection this long (stops FOLLOW/NO_CHAIR flicker)
MIN_DEPTH_PX = 20     # valid depth pixels needed inside the chair box, else NO_DEPTH (hold still)
LOG_DIR = os.path.expanduser('~/my_work/logs')


def next_log_path():
    os.makedirs(LOG_DIR, exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(LOG_DIR, 'safe_follow_%02d.csv' % n)):
        n += 1
    return os.path.join(LOG_DIR, 'safe_follow_%02d.csv' % n)


class SafeFollow(Node):
    def __init__(self, use_lidar):
        super().__init__('safe_follow')
        self.use_lidar = use_lidar
        self.pid_d = pid.PID(0.1, 0, 0)
        self.pid_angular = pid.PID(0.002, 0, 0)
        self.running = True
        self.lock = threading.Lock()
        self.box = None          # (x1, y1, x2, y2) of the largest chair
        self.box_time = 0.0
        self.depth_frame = None
        self.front_min = float('inf')
        self.last_scan = 0.0
        self.state = 'START'
        self.image_queue = queue.Queue(maxsize=2)
        self.bridge = CvBridge()

        self.pub = self.create_publisher(Twist, '/controller/cmd_vel', 1)
        self.create_subscription(Image, '/yolov5/object_image', self.image_cb, 1)
        self.create_subscription(Image, '/depth_cam/depth/image_raw', self.depth_cb, 1)
        self.create_subscription(ObjectsInfo, '/yolov5/object_detect', self.object_cb, 1)
        self.create_subscription(LaserScan, '/scan_raw', self.scan_cb, qos_profile_sensor_data)

        self.log_path = next_log_path()
        self.log_f = open(self.log_path, 'w', newline='')
        self.log = csv.writer(self.log_f)
        self.log.writerow(['t_s', 'state', 'lidar_on', 'chair_x_px', 'chair_depth_m',
                           'lidar_front_m', 'lin_requested', 'lin_sent', 'ang_sent'])
        self.t0 = time.monotonic()

        client = self.create_client(Trigger, '/controller_manager/init_finish')
        client.wait_for_service()
        client = self.create_client(Trigger, '/yolov5/start')
        client.wait_for_service()
        fut = client.call_async(Trigger.Request())
        rclpy.spin_until_future_complete(self, fut)

        self.stop_robot()
        threading.Thread(target=self.main, daemon=True).start()
        self.get_logger().info('\033[1;32mstart  target=%s  lidar=%s  stop_dist=%.2f m  max_speed=%.2f m/s  log=%s\033[0m'
                               % (TARGET, 'ON' if use_lidar else 'OFF', STOP_DIST, MAX_SPEED, self.log_path))

    # ---------- inputs ----------
    def object_cb(self, msg):
        best, best_area = None, 0
        for o in msg.objects:
            if o.class_name != TARGET:
                continue
            x1, y1, x2, y2 = (int(o.box[0]), int(o.box[1]), int(o.box[2]), int(o.box[3]))
            area = abs(x2 - x1) * abs(y2 - y1)
            if area > best_area:
                best_area = area
                best = (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
        if best is not None:
            self.box = best
            self.box_time = time.monotonic()

    def depth_cb(self, m):
        self.depth_frame = np.ndarray(shape=(m.height, m.width), dtype=np.uint16, buffer=m.data)

    def image_cb(self, m):
        img = np.array(self.bridge.imgmsg_to_cv2(m, 'rgb8'), dtype=np.uint8)
        if self.image_queue.full():
            self.image_queue.get()
        self.image_queue.put(img)

    def scan_cb(self, msg):
        m = float('inf')
        for i, r in enumerate(msg.ranges):
            if not (math.isfinite(r) and msg.range_min <= r <= msg.range_max):
                continue
            deg = math.degrees(msg.angle_min + i * msg.angle_increment)
            if abs((deg - FRONT_DEG + 180.0) % 360.0 - 180.0) <= FRONT_HALF and r < m:
                m = r
        self.front_min = m
        self.last_scan = time.monotonic()

    # ---------- output ----------
    def publish(self, lin, ang):
        with self.lock:
            if not self.running:
                return
            t = Twist()
            t.linear.x = float(lin)
            t.angular.z = float(ang)
            self.pub.publish(t)

    def stop_robot(self):
        for _ in range(5):
            self.pub.publish(Twist())
            time.sleep(0.02)

    def on_sigint(self, signum, frame):
        with self.lock:
            self.running = False          # worker can no longer publish
        self.stop_robot()
        self.get_logger().info('\033[1;31mCtrl+C -> 5 stop commands sent\033[0m')
        try:
            self.log_f.flush()
        except Exception:
            pass
        rclpy.try_shutdown()

    # ---------- follow logic (same math as chair_track.py) ----------
    def follow(self, rgb):
        """Returns (lin_requested, steer, chair_x, chair_depth_m, state).
        state is FOLLOW, NO_CHAIR or NO_DEPTH."""
        box = self.box
        if box is None or time.monotonic() - self.box_time > HOLD_S:
            return 0.0, 0.0, '', '', 'NO_CHAIR'
        h, w = rgb.shape[:-1]
        x1, y1, x2, y2 = box
        cx = (x1 + x2) // 2
        # steering: same math as chair_track
        err = 0 if abs(cx - w / 2) < 30 else cx - w / 2
        self.pid_angular.update(err)
        steer = common.set_range(self.pid_angular.output, -0.316, 0.316)

        depth = self.depth_frame
        if depth is None:
            return 0.0, steer, cx, '', 'NO_DEPTH'
        # backrest band: middle 50% of the box width, 10%-40% down from the top.
        # The lower half can be hidden by an obstacle in front (10-26: depth read
        # the foam box at 1.08 m, same as lidar 1.06 m, and the robot reversed).
        dh, dw = depth.shape
        sx, sy = dw / float(w), dh / float(h)
        bw, bh = x2 - x1, y2 - y1
        u1, u2 = int((x1 + bw * 0.25) * sx), int((x2 - bw * 0.25) * sx)
        v1, v2 = int((y1 + bh * 0.10) * sy), int((y1 + bh * 0.40) * sy)
        u1, v1 = max(u1, 0), max(v1, 0)
        u2, v2 = min(max(u2, u1 + 1), dw), min(max(v2, v1 + 1), dh)
        roi = depth[v1:v2, u1:u2]
        d = roi[np.logical_and(roi > 0, roi < 40000)]
        if len(d) < MIN_DEPTH_PX:
            # chair_track treated "no reading" as "60 cm -> reverse at 0.4 m/s".
            # Here: no reading -> do not drive.
            return 0.0, steer, cx, '', 'NO_DEPTH'
        dist = int(np.median(d) / 10)                      # cm
        raw_m = dist / 100.0
        dist = min(max(dist, 60), 600)
        if abs(dist - FOLLOW_CM) < 15:
            dist = FOLLOW_CM
        self.pid_d.update(dist - FOLLOW_CM)
        lin = -common.set_range(self.pid_d.output, -0.4, 0.4)
        return lin, steer, cx, raw_m, 'FOLLOW'

    def main(self):
        try:
            self.loop()
        finally:
            # If this thread ever dies for any reason, the last thing it sends is a stop.
            try:
                self.stop_robot()
                self.get_logger().info('\033[1;31mfollow thread ended -> stop sent\033[0m')
            except Exception:
                pass

    def loop(self):
        while self.running:
            try:
                img = self.image_queue.get(block=True, timeout=0.5)
            except queue.Empty:
                self.publish(0.0, 0.0)
                self.set_state('NO_IMAGE')
                continue
            try:
                lin_req, steer, cx, cm, state = self.follow(img)
            except Exception as e:
                self.get_logger().info(str(e))
                lin_req, steer, cx, cm, state = 0.0, 0.0, '', '', 'ERROR'
            lin = max(-MAX_REVERSE, min(MAX_SPEED, lin_req)) if state == 'FOLLOW' else 0.0

            front = self.front_min
            if self.use_lidar and lin != 0.0:
                if time.monotonic() - self.last_scan > SCAN_TIMEOUT:
                    lin, state = 0.0, 'NO_SCAN'
                elif lin > 0 and front < STOP_DIST:
                    lin, state = 0.0, 'LIDAR_STOP'

            ang = lin * math.tan(steer) / WHEELBASE
            if lin < 0:
                ang = -ang
            self.publish(lin, ang)
            self.set_state(state, front)

            self.log.writerow(['%.3f' % (time.monotonic() - self.t0), state, int(self.use_lidar), cx,
                               ('%.2f' % cm) if cm != '' else '',
                               '%.2f' % front if math.isfinite(front) else '',
                               '%.3f' % lin_req, '%.3f' % lin, '%.3f' % ang])

            # No camera window: over SSH there is no display, so cv2.imshow
            # raises and kills this thread (seen 10-26). Suspected (unverified)
            # cause of chair_track.py's runaway: thread died after sending one
            # drive command, and the robot kept that command. Stop with Ctrl+C.

    def set_state(self, state, front=float('inf')):
        if state != self.state:
            self.state = state
            extra = ('  lidar_front=%.2f m' % front) if math.isfinite(front) else ''
            self.get_logger().info('\033[1;33mSTATE %s%s\033[0m' % (state, extra))


def main():
    global TARGET
    use_lidar = '--no-lidar' not in sys.argv
    if '--target' in sys.argv:
        TARGET = sys.argv[sys.argv.index('--target') + 1]
    rclpy.init()
    node = SafeFollow(use_lidar)
    signal.signal(signal.SIGINT, node.on_sigint)
    try:
        rclpy.spin(node)
    except Exception:
        pass
    finally:
        try:
            node.log_f.close()
        except Exception:
            pass
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

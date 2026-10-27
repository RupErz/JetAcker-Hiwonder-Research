#!/usr/bin/env python3
# distance_log.py — READ-ONLY measurement tool (publishes nothing, never moves the robot).
#
# Logs, ~12 times a second:
#   - the closest lidar distance in FRONT of the robot (lidar 180 deg +/- 30, hand test 10-26)
#   - the velocity command currently going to the motors (/controller/cmd_vel)
# and prints one line every time the robot's behaviour changes
# (FORWARD / TURN / STOP / REVERSE), with the front distance at that moment.
#
# Use it next to any driving mode (app lidar avoid, app lidar follow, safe_follow):
#   python3 ~/my_work/distance_log.py avoid
#   python3 ~/my_work/distance_log.py follow
# Ctrl+C prints a summary. CSV: ~/my_work/logs/dist_<label>_NN.csv
import csv
import math
import os
import sys
import time

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

FRONT_DEG = 180.0
FRONT_HALF = 30.0
CMD_STALE = 0.5      # s: no command for this long -> show as "no cmd"
LOG_DIR = os.path.expanduser('~/my_work/logs')


def log_path(label):
    os.makedirs(LOG_DIR, exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(LOG_DIR, 'dist_%s_%02d.csv' % (label, n))):
        n += 1
    return os.path.join(LOG_DIR, 'dist_%s_%02d.csv' % (label, n))


def behaviour(lin, ang):
    if lin is None:
        return 'NO_CMD'
    if abs(lin) < 0.005 and abs(ang) < 0.01:
        return 'STOP'
    if lin < -0.005:
        return 'REVERSE'
    if abs(ang) >= 0.05:
        return 'TURN'
    return 'FORWARD'


class DistanceLog(Node):
    def __init__(self, label):
        super().__init__('distance_log')
        self.lin, self.ang, self.cmd_t = None, 0.0, 0.0
        self.state = None
        self.t0 = time.monotonic()
        self.events = []          # (t, state, front)
        self.fronts = []
        self.path = log_path(label)
        self.f = open(self.path, 'w', newline='')
        self.w = csv.writer(self.f)
        self.w.writerow(['t_s', 'front_m', 'lin_x', 'ang_z', 'behaviour'])
        self.create_subscription(LaserScan, '/scan_raw', self.scan_cb, qos_profile_sensor_data)
        self.create_subscription(Twist, '/controller/cmd_vel', self.cmd_cb, 10)
        print('distance_log start  label=%s  log=%s' % (label, self.path), flush=True)

    def cmd_cb(self, m):
        self.lin, self.ang, self.cmd_t = m.linear.x, m.angular.z, time.monotonic()

    def scan_cb(self, msg):
        front = float('inf')
        for i, r in enumerate(msg.ranges):
            if not (math.isfinite(r) and msg.range_min <= r <= msg.range_max):
                continue
            deg = math.degrees(msg.angle_min + i * msg.angle_increment)
            if abs((deg - FRONT_DEG + 180.0) % 360.0 - 180.0) <= FRONT_HALF and r < front:
                front = r
        now = time.monotonic()
        t = now - self.t0
        fresh = self.lin is not None and now - self.cmd_t <= CMD_STALE
        lin = self.lin if fresh else None
        ang = self.ang if fresh else 0.0
        b = behaviour(lin, ang)
        fs = '%.2f' % front if math.isfinite(front) else ''
        self.w.writerow(['%.3f' % t, fs, '' if lin is None else '%.3f' % lin, '%.3f' % ang, b])
        if math.isfinite(front):
            self.fronts.append(front)
        if b != self.state:
            self.state = b
            self.events.append((t, b, front))
            print('%7.2f s  %-8s front=%s m  lin=%s  ang=%.2f'
                  % (t, b, fs or '--', '--' if lin is None else '%.2f' % lin, ang), flush=True)

    def summary(self):
        self.f.flush()
        print('\n--- summary (%s) ---' % self.path)
        if self.fronts:
            print('closest front distance seen: %.2f m' % min(self.fronts))
        for t, b, fr in self.events:
            if b in ('TURN', 'STOP', 'REVERSE'):
                print('%7.2f s  %-8s at front=%s m' % (t, b, '%.2f' % fr if math.isfinite(fr) else '--'))
        self.f.close()


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else 'run'
    rclpy.init()
    node = DistanceLog(label)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.summary()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

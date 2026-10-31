#!/usr/bin/env python3
# save_frames.py — READ-ONLY. Saves 10 color pictures from the robot camera,
# one every 2 seconds, into ~/my_work/frames/ (frame_01.jpg ... frame_10.jpg).
# Never moves the robot.
import os
import time
import cv2
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

TOPIC = '/depth_cam/rgb/image_raw'
COUNT = 10
EVERY = 2.0
OUT = os.path.expanduser('~/my_work/frames')


class Saver(Node):
    def __init__(self):
        super().__init__('save_frames')
        os.makedirs(OUT, exist_ok=True)
        self.bridge = CvBridge()
        self.n = 0
        self.last = 0.0
        self.create_subscription(Image, TOPIC, self.cb, 1)
        print('waiting for camera on', TOPIC, flush=True)

    def cb(self, msg):
        now = time.monotonic()
        if now - self.last < EVERY or self.n >= COUNT:
            return
        self.last = now
        self.n += 1
        img = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        path = os.path.join(OUT, 'frame_%02d.jpg' % self.n)
        cv2.imwrite(path, img)
        print('saved', path, img.shape, flush=True)


def main():
    rclpy.init()
    node = Saver()
    try:
        while rclpy.ok() and node.n < COUNT:
            rclpy.spin_once(node, timeout_sec=0.5)
    except KeyboardInterrupt:
        pass
    print('done:', node.n, 'pictures in', OUT)
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()

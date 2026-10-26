#!/usr/bin/env python3
# lidar_check.py — READ-ONLY. Prints which lidar angle the closest object is at.
# Use: put your hand ~20 cm straight in front of the robot and read the angle.
# Publishes nothing; never moves the robot.
import math
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan


class LidarCheck(Node):
    def __init__(self):
        super().__init__('lidar_check')
        self.last = 0.0
        self.create_subscription(LaserScan, '/scan_raw', self.cb, qos_profile_sensor_data)
        self.get_logger().info('lidar_check start (Ctrl+C to quit)')

    def cb(self, msg):
        now = self.get_clock().now().nanoseconds / 1e9
        if now - self.last < 1.0:          # print once per second
            return
        self.last = now
        best_r, best_deg = float('inf'), None
        for i, r in enumerate(msg.ranges):
            if math.isfinite(r) and msg.range_min <= r <= msg.range_max and r < best_r:
                a = msg.angle_min + i * msg.angle_increment
                best_r = r
                best_deg = math.degrees(math.atan2(math.sin(a), math.cos(a)))  # -180..180
        if best_deg is None:
            print('no valid points')
        else:
            print(f'closest: {best_r:.2f} m at {best_deg:+.0f} deg   '
                  f'(angle_min {math.degrees(msg.angle_min):+.0f}, angle_max {math.degrees(msg.angle_max):+.0f})')


def main():
    rclpy.init()
    node = LidarCheck()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()

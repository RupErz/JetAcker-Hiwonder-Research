import sys, time, math, rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from nav2_msgs.msg import ParticleCloud
from geometry_msgs.msg import PoseWithCovarianceStamped
from nav_msgs.msg import Odometry

class Logger(Node):
    def __init__(self, path):
        super().__init__('amcl_logger')
        self.f = open(path, 'w')
        self.f.write('time_s,event,n_particles,x,y,yaw_deg,driven_m\n')
        self.t0 = time.time(); self.dist = 0.0; self.last = None
        self.create_subscription(ParticleCloud, '/particle_cloud', self.on_cloud, qos_profile_sensor_data)
        self.create_subscription(PoseWithCovarianceStamped, '/amcl_pose', self.on_pose, 10)
        self.create_subscription(Odometry, '/odom', self.on_odom, qos_profile_sensor_data)
    def t(self): return time.time() - self.t0
    def on_odom(self, m):
        p = m.pose.pose.position
        if self.last: self.dist += math.hypot(p.x - self.last[0], p.y - self.last[1])
        self.last = (p.x, p.y)
    def on_cloud(self, m):
        line = f'{self.t():.2f},update,{len(m.particles)},,,,{self.dist:.2f}'
        self.f.write(line + '\n'); self.f.flush(); print(line)
    def on_pose(self, m):
        p = m.pose.pose.position; q = m.pose.pose.orientation
        yaw = math.degrees(math.atan2(2*(q.w*q.z + q.x*q.y), 1 - 2*(q.y*q.y + q.z*q.z)))
        line = f'{self.t():.2f},pose,,{p.x:.2f},{p.y:.2f},{yaw:.1f},{self.dist:.2f}'
        self.f.write(line + '\n'); self.f.flush(); print(line)

rclpy.init(); n = Logger(sys.argv[1])
try: rclpy.spin(n)
except KeyboardInterrupt: pass

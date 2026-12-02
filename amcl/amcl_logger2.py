import sys, time, math, rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from nav2_msgs.msg import ParticleCloud
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist

def yaw_of(q): return math.degrees(math.atan2(2*(q.w*q.z + q.x*q.y), 1 - 2*(q.y*q.y + q.z*q.z)))

class Logger(Node):
    def __init__(self, path):
        super().__init__('amcl_logger2')
        self.f = open(path, 'w'); self.f.write('time_s,event,n_particles,odom_yaw_deg,driven_m,cmd_lin,cmd_ang\n')
        self.t0 = time.time(); self.dist = 0.0; self.last = None; self.yaw = 0.0
        self.create_subscription(ParticleCloud, '/particle_cloud', self.on_cloud, qos_profile_sensor_data)
        self.create_subscription(Odometry, '/odom', self.on_odom, qos_profile_sensor_data)
        for topic in ['/cmd_vel', '/controller/cmd_vel', '/app/cmd_vel']:
            self.create_subscription(Twist, topic, lambda m, tp=topic: self.on_cmd(m, tp), 10)
        self.create_timer(10.0, self.tick)
    def t(self): return time.time() - self.t0
    def out(self, line): self.f.write(line + '\n'); self.f.flush(); print(line)
    def on_odom(self, m):
        p = m.pose.pose.position; self.yaw = yaw_of(m.pose.pose.orientation)
        if self.last: self.dist += math.hypot(p.x - self.last[0], p.y - self.last[1])
        self.last = (p.x, p.y)
    def tick(self): self.out(f'{self.t():.1f},odom,,{self.yaw:.1f},{self.dist:.3f},,')
    def on_cloud(self, m): self.out(f'{self.t():.1f},AMCL_UPDATE,{len(m.particles)},{self.yaw:.1f},{self.dist:.3f},,')
    def on_cmd(self, m, tp):
        if abs(m.linear.x) > 1e-3 or abs(m.angular.z) > 1e-3:
            self.out(f'{self.t():.1f},cmd {tp},,{self.yaw:.1f},{self.dist:.3f},{m.linear.x:.2f},{m.angular.z:.2f}')

rclpy.init(); n = Logger(sys.argv[1])
try: rclpy.spin(n)
except KeyboardInterrupt: pass

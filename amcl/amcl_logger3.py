import sys, time, math, rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from nav2_msgs.msg import ParticleCloud
from geometry_msgs.msg import PoseWithCovarianceStamped

def yaw_of(q): return math.atan2(2*(q.w*q.z + q.x*q.y), 1 - 2*(q.y*q.y + q.z*q.z))

class Logger(Node):
    def __init__(self, path):
        super().__init__('amcl_logger3')
        self.f = open(path, 'w'); self.f.write('time_s,n_particles,n_boxes,n_far_1m,est_x,est_y\n')
        self.t0 = time.time(); self.est = None
        self.create_subscription(ParticleCloud, '/particle_cloud', self.on_cloud, qos_profile_sensor_data)
        self.create_subscription(PoseWithCovarianceStamped, '/amcl_pose', self.on_pose, 10)
    def on_pose(self, m): self.est = (m.pose.pose.position.x, m.pose.pose.position.y)
    def on_cloud(self, m):
        boxes = set(); far = 0
        for p in m.particles:
            x = p.pose.position.x; y = p.pose.position.y; a = math.degrees(yaw_of(p.pose.orientation))
            boxes.add((math.floor(x/0.5), math.floor(y/0.5), math.floor(a/10)))
            if self.est and math.hypot(x-self.est[0], y-self.est[1]) > 1.0: far += 1
        ex, ey = self.est if self.est else (float('nan'), float('nan'))
        line = f'{time.time()-self.t0:.1f},{len(m.particles)},{len(boxes)},{far},{ex:.2f},{ey:.2f}'
        self.f.write(line + '\n'); self.f.flush(); print(line)

rclpy.init(); n = Logger(sys.argv[1])
try: rclpy.spin(n)
except KeyboardInterrupt: pass

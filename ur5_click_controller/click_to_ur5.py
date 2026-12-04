import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PointStamped
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration


class ClickToUR5(Node):
def __init__(self):
    super().__init__('click_to_ur5')
    self.declare_parameter('threshold_z', 0.0)
    self.declare_parameter('up_pos', -1.9)
    self.declare_parameter('down_pos', -1.1)

    self.joint_names = [
        'shoulder_pan_joint',
        'shoulder_lift_joint',
        'elbow_joint',
        'wrist_1_joint',
        'wrist_2_joint',
        'wrist_3_joint',
    ]
    self.current_positions = [0.0, -1.57, 0.0, -1.57, 0.0, 0.0]

    self.sub = self.create_subscription(
        PointStamped, '/clicked_point', self.on_click, 10
    )
    self.pub = self.create_publisher(
        JointTrajectory,
        '/scaled_joint_trajectory_controller/joint_trajectory',
        10,
    )
    self.get_logger().info('Gotowy: użyj w RViz2 narzędzia "Publish Point".')

def on_click(self, msg: PointStamped):
    threshold = float(self.get_parameter('threshold_z').value)
    target_lift = (
        float(self.get_parameter('up_pos').value)
        if msg.point.z >= threshold
        else float(self.get_parameter('down_pos').value)
    )

    positions = list(self.current_positions)
    positions[1] = target_lift
    self.current_positions = positions

    traj = JointTrajectory()
    traj.joint_names = self.joint_names

    point = JointTrajectoryPoint()
    point.positions = positions
    point.time_from_start = Duration(sec=1, nanosec=500_000_000)
    traj.points.append(point)

    self.pub.publish(traj)
    direction = 'GÓRA' if msg.point.z >= threshold else 'DÓŁ'
    self.get_logger().info(
        f'Klik ({msg.point.x:.2f}, {msg.point.y:.2f}, {msg.point.z:.2f}) -> {direction}, shoulder_lift={target_lift:.2f}'
    )


def main(args=None):
rclpy.init(args=args)
node = ClickToUR5()
try:
    rclpy.spin(node)
except KeyboardInterrupt:
    pass
finally:
    node.destroy_node()
    rclpy.shutdown()

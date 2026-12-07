import threading
import cv2
import numpy as np

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PointStamped
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration


class ClickToUR5(Node):
    def __init__(self):
        super().__init__('click_to_ur5')
        self.declare_parameter('up_pos', -2.2)
        self.declare_parameter('down_pos', -1.0)
        self.declare_parameter('left_pos', 1.2)
        self.declare_parameter('right_pos', -1.2)
        self.declare_parameter('center_pos', 0.0)
        self.declare_parameter('threshold_z', 0.0)

        self.joint_names = [
            'shoulder_pan_joint',
            'shoulder_lift_joint',
            'elbow_joint',
            'wrist_1_joint',
            'wrist_2_joint',
            'wrist_3_joint',
        ]
        self.current_positions = [0.0, -1.57, 1.57, -1.57, -1.57, 0.0]
        self.target_positions = list(self.current_positions)
        self.last_click = None

        self.sub = self.create_subscription(
            PointStamped, '/clicked_point', self.on_rviz_click, 10
        )
        self.traj_pub = self.create_publisher(
            JointTrajectory,
            '/scaled_joint_trajectory_controller/joint_trajectory',
            10,
        )
        self.joint_pub = self.create_publisher(JointState, '/joint_states', 10)
        self.timer = self.create_timer(0.05, self.update_joints)
        self.get_logger().info(
            'Node gotowy: klikaj w "control_ur" (lewo/prawo/srodek oraz gora/dol) lub w RViz2.'
        )

    def publish_trajectory(self, info: str):
        traj = JointTrajectory()
        traj.joint_names = self.joint_names

        point = JointTrajectoryPoint()
        point.positions = list(self.target_positions)
        point.time_from_start = Duration(sec=1, nanosec=500_000_000)
        traj.points.append(point)
        self.traj_pub.publish(traj)

        self.get_logger().info(
            f'[{info}] -> pan={self.target_positions[0]:.2f}, lift={self.target_positions[1]:.2f}'
        )

    def on_window_click(self, x: int, y: int, w: int, h: int):
        self.last_click = (x, y)

        left_pos = float(self.get_parameter('left_pos').value)
        right_pos = float(self.get_parameter('right_pos').value)
        center_pos = float(self.get_parameter('center_pos').value)
        up_pos = float(self.get_parameter('up_pos').value)
        down_pos = float(self.get_parameter('down_pos').value)

        self.target_positions = list(self.target_positions)

        if x < w // 3:
            self.target_positions[0] = left_pos
            yaw_label = 'LEWO'
        elif x > (2 * w) // 3:
            self.target_positions[0] = right_pos
            yaw_label = 'PRAWO'
        else:
            self.target_positions[0] = center_pos
            yaw_label = 'SRODEK'

        is_up = y < (h // 2)
        self.target_positions[1] = up_pos if is_up else down_pos
        lift_label = 'GORA' if is_up else 'DOL'

        self.publish_trajectory(f'control_ur ({x}, {y}) -> {yaw_label} + {lift_label}')

    def on_rviz_click(self, msg: PointStamped):
        threshold = float(self.get_parameter('threshold_z').value)
        up_pos = float(self.get_parameter('up_pos').value)
        down_pos = float(self.get_parameter('down_pos').value)

        self.target_positions = list(self.target_positions)
        is_up = msg.point.z >= threshold
        self.target_positions[1] = up_pos if is_up else down_pos
        self.publish_trajectory(f'RViz z={msg.point.z:.2f} -> {"GORA" if is_up else "DOL"}')

    def update_joints(self):
        step = 0.04
        for i in range(len(self.current_positions)):
            diff = self.target_positions[i] - self.current_positions[i]
            if abs(diff) <= step:
                self.current_positions[i] = self.target_positions[i]
            else:
                self.current_positions[i] += step if diff > 0.0 else -step

        js = JointState()
        js.header.stamp = self.get_clock().now().to_msg()
        js.name = self.joint_names
        js.position = list(self.current_positions)
        self.joint_pub.publish(js)


def run_control_window(node: ClickToUR5):
    w, h = 480, 360
    win_name = 'control_ur'
    cv2.namedWindow(win_name, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(win_name, w, h)

    def mouse_cb(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN and rclpy.ok():
            node.on_window_click(x, y, w, h)

    cv2.setMouseCallback(win_name, mouse_cb)

    while rclpy.ok():
        canvas = np.zeros((h, w, 3), dtype=np.uint8)
        if node.last_click is not None:
            cv2.circle(canvas, node.last_click, 6, (0, 200, 255), -1)

        cv2.imshow(win_name, canvas)
        key = cv2.waitKey(30) & 0xFF
        if key == 27 or key == ord('q'):
            break

    cv2.destroyAllWindows()


def main(args=None):
    rclpy.init(args=args)
    node = ClickToUR5()
    spin_thread = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    spin_thread.start()

    try:
        run_control_window(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

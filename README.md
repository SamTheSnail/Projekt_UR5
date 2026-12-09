# ur5_click_controller

Pakiet ROS 2 Humble do sterowania ramieniem robota UR5 za pomoca okna OpenCV (control_ur) oraz klikniec w RViz2 (/clicked_point).

## Wezly i tematy
- Wezel: /click_to_ur5 (ur5_click_controller/click_to_ur5.py)
- Publikuje: /scaled_joint_trajectory_controller/joint_trajectory (JointTrajectory) oraz /joint_states (JointState)
- Subskrybuje: /clicked_point (PointStamped)

## Przeliczanie ruchu
- Okno control_ur: wspolrzedne (x, y) z klikniecia mapowane sa na katy w radianach: os X (lewo/srodek/prawo) na shoulder_pan_joint, os Y (gora/dol) na shoulder_lift_joint.
- RViz2 (/clicked_point): wspolrzedne (x, y, z) mapowane sa na obrot w poziomie (atan2(y, x) -> shoulder_pan_joint) oraz wysokosc/pochylenie (shoulder_lift_joint) w bezpiecznych limitach.

## Uruchomienie (Docker ros2_humble_dev)
1. Na hoscie:
   xhost +local:docker
   docker exec -it ros2_humble_dev bash

2. W kontenerze:
   cd /rso2_ws_projekt
   source /opt/ros/humble/setup.bash
   colcon build --packages-select ur5_click_controller
   source install/setup.bash
   ros2 launch ur5_click_controller ur5_demo.launch.py

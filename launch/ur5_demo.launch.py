from launch import LaunchDescription
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    urdf_path = PathJoinSubstitution(
        [FindPackageShare('ur_description'), 'urdf', 'ur.urdf.xacro']
    )
    rviz_config = PathJoinSubstitution(
        [FindPackageShare('ur_description'), 'rviz', 'view_robot.rviz']
    )

    robot_description_content = ParameterValue(
        Command(
            [
                FindExecutable(name='xacro'),
                ' ',
                urdf_path,
                ' ',
                'name:=ur5 ',
                'ur_type:=ur5 ',
                'tf_prefix:=""',
            ]
        ),
        value_type=str,
    )

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description_content}],
    )

    click_controller_node = Node(
        package='ur5_click_controller',
        executable='click_to_ur5',
        output='screen',
        parameters=[
            {
                'threshold_z': 0.0,
                'up_pos': -2.2,
                'down_pos': -1.0,
            }
        ],
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
    )

    return LaunchDescription(
        [
            robot_state_publisher_node,
            click_controller_node,
            rviz_node,
        ]
    )

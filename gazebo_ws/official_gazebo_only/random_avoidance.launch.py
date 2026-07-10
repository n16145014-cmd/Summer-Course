from launch import LaunchDescription
from launch.actions import ExecuteProcess, RegisterEventHandler, TimerAction
from launch.event_handlers import OnProcessExit


def generate_launch_description():
    project_dir = "/home/lai/Desktop/summer_course/gazebo_ws/official_gazebo_only"

    generate_random_world = ExecuteProcess(
        cmd=[
            "python3",
            "generate_random_world.py",
        ],
        cwd=project_dir + "/random_map",
        output="screen",
    )

    start_gazebo = ExecuteProcess(
        cmd=[
            "ign",
            "gazebo",
            "-r",
            "random_map/robot_Automation_random.sdf",
        ],
        cwd=project_dir,
        output="screen",
    )

    start_lidar_node = ExecuteProcess(
        cmd=[
            "./lidar_node",
        ],
        cwd=project_dir + "/build",
        output="screen",
    )

    start_after_generation = RegisterEventHandler(
        OnProcessExit(
            target_action=generate_random_world,
            on_exit=[
                start_gazebo,
                TimerAction(
                    period=3.0,
                    actions=[
                        start_lidar_node,
                    ],
                ),
            ],
        )
    )

    return LaunchDescription([
        generate_random_world,
        start_after_generation,
    ])

""" Launch file for starting the high planner node and describing its configuration parameters."""
# IMPORTS
# standard libraries 
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    # Configuration parameters
    HP_config = LaunchConfiguration('HP_config')

    HP_config_arg = DeclareLaunchArgument('HP_config',
                                         default_value='HP_default.yaml',
                                         description="Path to the High Planner configuration file.")
        
    # Node
    high_planner_node = Node(
                package='high_planner',
                executable='high_planner_node',
                name='high_planner',
                output='screen',
                arguments=[
                    '--HP_config', HP_config
                ],
                ros_arguments=[
                    '--log-level', "high_planner:=INFO",
                    #'--log-level', "high_planner.adapter:=INFO",       # Overrides general 'high_planner' logging level
                    #'--log-level', "high_planner.solver:=DEBUG",
                ],
            )  


    return LaunchDescription([
        HP_config_arg,
        high_planner_node
    ])
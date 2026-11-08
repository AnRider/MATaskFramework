""" Launch file for starting the mission manager node and describing its configuration parameters."""
# IMPORTS
# standard libraries 
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution 
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.actions import Shutdown

# internal modules

def generate_launch_description():

    # Initial scenario paramater
    scenario = LaunchConfiguration('initial_scenario')

    scenario_arg = DeclareLaunchArgument('initial_scenario',
                                         default_value=PathJoinSubstitution([
                                                        FindPackageShare('scenarios'), 
                                                        'scenario_basic_sim_2_5.yaml'
                                                        ]),
                                         description="Path to the scenario configuration file.")
        

    # Configuration parameter
    # Includes planning policy
    MM_config = LaunchConfiguration('MM_config')

    MM_config_arg = DeclareLaunchArgument('MM_config',
                                         default_value='MM_default.yaml',
                                         description="Mission Manager configuration file name"
                                         "(in mission_manager/config)")
        



    # Node
    mission_manager_node = Node(
                package='mission_manager',
                executable='mission_manager_node',
                name='mission_manager',
                output='screen',
                arguments=[
                    '--initial_scenario', scenario,
                    '--MM_config', MM_config
                ],
                ros_arguments=[
                    '--log-level', 'INFO'
                ],
                on_exit=Shutdown()
            )  


    return LaunchDescription([
        scenario_arg,
        MM_config_arg,
        mission_manager_node
    ])
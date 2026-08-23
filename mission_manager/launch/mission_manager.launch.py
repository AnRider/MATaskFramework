""" Launch file for starting the mission manager node and describing its configuration parameters."""
# IMPORTS
# standard libraries 
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution 
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

# internal modules

def generate_launch_description():

    # Configuration parameters
    scenario = LaunchConfiguration('initial_scenario')

    scenarios_path = PathJoinSubstitution([FindPackageShare('scenarios'),'src'])

    scenario_arg = DeclareLaunchArgument('initial_scenario',
                                         default_value=PathJoinSubstitution([
                                                        FindPackageShare('scenarios'), 
                                                        'scenario_basic_sim_2_5.yaml'
                                                        ]),
                                         description="Path to the scenario configuration file.")
        
    # TODO: 
    #planning_policy = LaunchConfiguration('planning_policy')



    # Node
    mission_manager_node = Node(
                package='mission_manager',
                executable='mission_manager_node',
                name='mission_manager',
                output='screen',
                arguments=[
                    '--initial_scenario', scenario
                ],
                ros_arguments=[
                    '--log-level', 'INFO'
                ],
            )  


    return LaunchDescription([
        scenario_arg,
        mission_manager_node
    ])
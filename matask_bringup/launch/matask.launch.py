""""
Launch file for global system bringup, including:
- One High Planner Node
- One Mission Manager
- N Agent Plan Handlers defined st initial scenario
"""
# IMPORTS
# standard libraries 
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    # Declare the scenario launch argument.
    scenario = LaunchConfiguration('scenario')
    
    scenario_arg = DeclareLaunchArgument('scenario',
                                         default_value=PathJoinSubstitution([
                                                        FindPackageShare('scenarios'), 
                                                        'scenario_basic_sim_2_5.yaml'
                                                        ]),
                                         description="Path to the scenario configuration file containing " \
                                                     "the initial tasks and agents information. ")

    # Mission Manager Configuration parameter (includes planning policy)
    MM_config = LaunchConfiguration('MM_config')

    MM_config_arg = DeclareLaunchArgument('MM_config',
                                         default_value='MM_default.yaml',
                                         description="Mission Manager configuration file name"
                                         "(in mission_manager/config)")

    # High Planner Configuration parameter (includes solver)
    HP_config = LaunchConfiguration('HP_config')

    HP_config_arg = DeclareLaunchArgument('HP_config',
                                         default_value='HP_default.yaml',
                                         description="High Planner configuration file name"
                                                     "(in high_planner/config)")
     

    # All individual launchs are called, passing scenario info when necessary
    nodes = []

    # Mission Manager Node
    nodes.append(
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                PathJoinSubstitution([
                    FindPackageShare('mission_manager'),
                    'launch',
                    'mission_manager.launch.py'
                ])
            ),
            launch_arguments={
                'initial_scenario': scenario,
                'MM_config' : MM_config
            }.items()
        )
    )

    # High Planner Node
    nodes.append(
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                PathJoinSubstitution([
                    FindPackageShare('high_planner'),
                    'launch',
                    'high_planner_node.launch.py'
                ])
            ),
            launch_arguments={
                'HP_config': HP_config
            }.items()
        )
    )
    
    # Agents Plant Handlers Nodes
    
    nodes.append(
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                PathJoinSubstitution([
                    FindPackageShare('agent_plan_handler'),
                    'launch',
                    'agent_plan_handler_node.launch.py'
                ])
            ),
            launch_arguments={
                'scenario': scenario
            }.items()
        )
    )
    
    # TODO -Simulation launch

    return LaunchDescription([
        scenario_arg,
        MM_config_arg,
        HP_config_arg,
        *nodes 
    ])
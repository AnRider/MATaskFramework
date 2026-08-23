""""
Launch file for starting one Agent Plan Handler node for each
agent defined in the configured scenario.
"""
# IMPORTS
# standard libraries 
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution 
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
import yaml

def launch_agents(context):
    # Get the scenario path from the launch argument.
    scenario = LaunchConfiguration('scenario')
    scenario_path = scenario.perform(context)

    # Load the scenario configuration.
    with open(scenario_path, 'r') as f:
        scenario_data = yaml.safe_load(f)

    nodes = []

    # Create one Agent Plan Handler node for each configured agent.
    for agent in scenario_data['agents_list']:
        agent_id = agent["agent_id"]
        description = agent["agent_description"]


        nodes.append(
            Node(
                package="agent_plan_handler",
                executable="agent_plan_handler_node",
                name=f"agent_plan_handler_{agent_id}",
                arguments=[
                        "--agent_id", str(agent_id),
                        "--agent_description", description,
                    ],
                ros_arguments=[
                    '--log-level', 'INFO'
                    ],
                output='screen',
            )
        )
    
    return nodes

def generate_launch_description():
    # Declare the scenario launch argument.
    scenario_arg = DeclareLaunchArgument('scenario',
                                         default_value=PathJoinSubstitution([
                                                        FindPackageShare('scenarios'), 
                                                        'scenario_basic_sim_2_5.yaml'
                                                        ]),
                                         description="Path to the scenario configuration file containg the agent list.")

    # Nodes are launched once the scenario configuration is loaded.
        
    return LaunchDescription([
        scenario_arg,
        OpaqueFunction(function=launch_agents)      
    ])





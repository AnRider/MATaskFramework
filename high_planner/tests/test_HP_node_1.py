""" Base funcionality test for High Planner Node """
# IMPORTS
# standard libraries 
import rclpy
from rich import print

# internal modules
from high_planner.high_planner_node import HighPlannerNode
from core.task_base import *
from core.agent_base import *
from core.mission_base import *
from core.communication_base import HighPlannerCall
from interfaces.msg import HighPlannerCall as HighPlannerCallMsg

# Start ros2
rclpy.init()

HP = HighPlannerNode(HP_config_file="HP_default.yaml")

# create a High Planner Call message
# Task example
task_description = TaskDescription()
task_description.add_agent_requirement('transportador')
task_properties = TaskProperties(deadline_time = 10)
task = TaskInstance(1, task_description, task_properties)

# Agent example
agent_decription = AgentDescription().add_agent_capacity("transportador")
agent = AgentInstance(1, agent_decription)
# Mission propieties
mp = MissionProperties(mission_deadline=100)

# using internal serialization
call = HighPlannerCall(mp,[task],[agent])
call_msg = call.to_json()

HP.receive_high_planner_call(call_msg)
# IMPORTS
# standard libraries 
from rich import print
import rclpy
from time import sleep

# internal modules
from core.agent_base import AgentDescription
from core.communication_base import OutcomeUpdate, AgentAssignments, TaskAssignment
from core.task_base import AgentRequirement, TaskOutcome, TaskDescription
from agent_plan_handler.agent_plan_handler_node import AgentPlanHandlerNode

# Start ros2
rclpy.init()

# Agent PH instance:
a_description = AgentDescription(role_capacities = ["base"])
agent = AgentPlanHandlerNode(description=a_description, agent_id = 1)

# Add tasks assigment
task = TaskAssignment(3)
task2 = TaskAssignment(4)
agent_assignments = AgentAssignments(agent_id=1,assignment_queue=[task,task2])
agent.process_agent_assignments(agent_assignments)
print("Here")

# TODO : use ros for ticking automatelly
tree = agent.BT

while True:
    tree.tick()

    sleep(0.1)    # 10 Hz
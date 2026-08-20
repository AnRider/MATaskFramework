# IMPORTS
# standard libraries 
from rich import print
from time import sleep

# internal modules
from core.agent_base import AgentDescription
from agent_plan_handler.agent_plan_handler_class import AgentPlanHandler
from core.communication_base import TaskAssignment, AgentAssignments

# Agent PH instance:
a_description = AgentDescription(role_capacities = ["base"])
plan_handler = AgentPlanHandler(description=a_description, agent_id = 1)

# Add tasks assigment
task = TaskAssignment(3)
task2 = TaskAssignment(4)
agent_assignments = AgentAssignments(agent_id=1,assignment_queue=[task,task2])
plan_handler.process_agent_assignments(agent_assignments)

print(plan_handler)

# Tick tree to start functionality
tree = plan_handler.BT
while True:
    tree.tick()

    sleep(0.1)    # 10 Hz
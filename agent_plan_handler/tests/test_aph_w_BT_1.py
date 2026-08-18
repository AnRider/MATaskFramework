# IMPORTS
# standard libraries 
from rich import print
from time import sleep

# internal modules
from core.agent_base import AgentDescription
from agent_plan_handler.agent_plan_handler_base import AgentPlanHandler
from core.communication_base import Assignment

# Agent PH instance:
a_description = AgentDescription(role_capacities = ["base"])
plan_handler = AgentPlanHandler(description=a_description, agent_id = 1)

# Add tasks assigment
task = Assignment(3)
task2 = Assignment(4)
plan_handler.process_task_assigment([task,task2])

print(plan_handler)

# Tick tree to start functionality
tree = plan_handler.BT
while True:
    tree.tick()

    sleep(0.1)    # 10 Hz
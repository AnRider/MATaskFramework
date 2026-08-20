# IMPORTS
# standard libraries 
import py_trees
import time

from agent_plan_handler.agent_plan_handler_class import AgentPlanHandler
from agent_plan_handler.behaviour_trees.root_tree import create_root_tree, print_tree

from core.agent_base import AgentDescription,AgentInstance
from core.task_base import TaskAssigment

# Agent instance:
a_description = AgentDescription(role_capacities = ["base"])
#agent = AgentInstance(1,a_description)

task = TaskAssigment(3)
task2 = TaskAssigment(4)

# Create AgentPlanHandler
plan_handler = AgentPlanHandler(agent_id=1,description = a_description)
plan_handler.process_task_assigment([task,task2])

root = create_root_tree(plan_handler)
tree = py_trees.trees.BehaviourTree(root)

print_tree(tree)

while True:
    tree.tick()

    #if tree.root.status != py_trees.common.Status.RUNNING:
    #    break

    time.sleep(0.1)    # 10 Hz

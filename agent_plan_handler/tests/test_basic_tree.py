import py_trees
import time

from agent_plan_handler.behaviour_trees.root_tree import create_root_tree, print_tree

from core.agent_base import AgentDescription,AgentInstance
from core.task_base import TaskAssigment

# Agent instance:
a_description = AgentDescription(role_capacities = ["base"])
agent = AgentInstance(1,a_description)

task = TaskAssigment(3)

tree = create_root_tree(agent,task)

print_tree(tree)

while True:
    tree.tick()

    if tree.root.status != py_trees.common.Status.RUNNING:
        break

    time.sleep(0.1)    # 10 Hz

status = tree.root.status

print(status)
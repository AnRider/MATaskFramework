import py_trees 

from agent_plan_handler.behaviour_trees.subtrees.initial_subtree import create_initial_subtree
from agent_plan_handler.behaviour_trees.subtrees.task_execution_subtrees import task_simulation_subtree
from agent_plan_handler.behaviour_trees.composites.TryFinally_composite import TryFinally
from agent_plan_handler.behaviour_trees.behaviours import core_behaviours


def create_root_tree(agent_plan_handler):

    root = py_trees.composites.Sequence(
        name="Root",
        memory=True
    )
   
    initial_assigment_subtree = create_initial_subtree(agent_plan_handler)

    excecution_subtree = task_simulation_subtree.simple_task_simulation()


    try_finally = TryFinally()
    try_finally.add_children([excecution_subtree , core_behaviours.SendOutcome(agent_plan_handler)])
    

    root.add_children([initial_assigment_subtree,
                       try_finally])

    return py_trees.trees.BehaviourTree(root)

def print_tree(tree : py_trees.trees.BehaviourTree):
    print(py_trees.display.unicode_tree(tree.root))

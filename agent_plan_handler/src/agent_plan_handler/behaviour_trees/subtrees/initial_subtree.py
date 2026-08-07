import py_trees

from agent_plan_handler.behaviour_trees.behaviours import core_behaviours

def create_initial_subtree(agent_plan_handler):

    ask = py_trees.composites.Sequence("ask_assigment",memory=False)

    ask.add_children([core_behaviours.WaitAssigment(agent_plan_handler),
                      core_behaviours.AskAssigment(agent_plan_handler),
                      core_behaviours.AcceptAssigment(agent_plan_handler)])

    init_root = py_trees.composites.Selector("initial_root",memory=False)

    init_root.add_children([ask, core_behaviours.RejectAssigment(agent_plan_handler)])

    return init_root
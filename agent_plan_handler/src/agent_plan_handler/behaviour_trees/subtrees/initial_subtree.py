import py_trees

from agent_plan_handler.behaviour_trees.behaviours import core_behaviours

def create_initial_subtree(agent_plan_handler):

    ask = py_trees.composites.Sequence("ask_assigment",memory=False)

    ask.add_children([core_behaviours.WaitAssignment(agent_plan_handler),
                      core_behaviours.CheckAssignment(agent_plan_handler),
                      core_behaviours.AcceptAssignment(agent_plan_handler),
                      core_behaviours.SendUpdate(agent_plan_handler)])

    init_root = py_trees.composites.Selector("initial_root",memory=False)

    init_root.add_children([ask, core_behaviours.RejectAssignment(agent_plan_handler)])

    return init_root
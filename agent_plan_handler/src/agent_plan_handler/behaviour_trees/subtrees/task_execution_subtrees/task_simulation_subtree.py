import py_trees

from agent_plan_handler.behaviour_trees.behaviours import sim_exc_behaviours

def simple_task_simulation(agent_plan_handler ,task_duration : int = 10, p_success : float = 0.8, speed = 4.0 ):

    exc_root = py_trees.composites.Sequence("SimpleTaskSimulation",memory=True)

    exc_root.add_children([ sim_exc_behaviours.SimMovement(agent_plan_handler, speed ),
                            sim_exc_behaviours.SimFixedDuration(agent_plan_handler, task_duration),
                            sim_exc_behaviours.SimProbOutcome(p_success)
                          ])
    
    return exc_root
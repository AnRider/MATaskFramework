import py_trees

from agent_plan_handler.behaviour_trees.behaviours import general_execution_behaviours

def simple_task_simulation():

    exc_root = py_trees.composites.Sequence("SimpleTaskExecution",memory=True)

    exc_root.add_children([general_execution_behaviours.GoToTask(), 
                           general_execution_behaviours.SimulateTaskExecution()
                        ])

    return exc_root
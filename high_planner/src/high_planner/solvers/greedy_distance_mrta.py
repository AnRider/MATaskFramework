# IMPORTS
# external libraries
import numpy as np

# internal modules
from high_planner.high_planner_solver import *

class greedy_distance_mrta(HighPlannerSolver):

    def solve_task_allocation(self, problem_dimensions : tuple[int, int],
                                    task_matrix  : list[list], 
                                    agent_matrix : list[list], 
                                    compatibility_matrix : list[list[bool]]) :
        """ _summary_

            Args:
                problem_dimensions (tuple[int, int]):
                    Tuple ``(num_tasks, num_agents)``.

                task_matrix (list[list]):
                    List of tasks in the form ``["Tn", x_coordinate, y_coordinate]``,
                    where ``n`` is the task identifier.

                agent_matrix (list[list]):
                    List of agents in the form ``["Rn", x_coordinate, y_coordinate]``,
                    where ``n`` is the agent identifier.

                compatibility_matrix (list[list[bool]]):
                    Boolean matrix describing task-agent compatibility. Rows correspond
                    to tasks and columns correspond to agents. A value of ``True`` at
                    position ``(i, j)`` indicates that agent ``j`` is capable of
                    executing task ``i``.
        """

        print("LLamada realizada con exito")
        assignment_list = []
        # TODO


        # Assigmen simulation: [An,Tn]
        assignment_list = [[1,1]#, 
                           #[2,3],
                           #[3,1]
                           ]

        return assignment_list

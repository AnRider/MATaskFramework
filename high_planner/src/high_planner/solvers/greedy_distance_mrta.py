# IMPORTS
# external libraries
import numpy as np

# internal modules
from high_planner.high_planner_solver import *

class greedy_distance_mrta(HighPlannerSolver):

    def solve_task_allocation(self, problem_dimensions : tuple[int, int],
                                    task_locations  : np.ndarray, 
                                    agent_locations : np.ndarray, 
                                    compatibility_matrix : np.ndarray
                                    ) -> list[tuple[int, int]] :
        """ _summary_

            Args:
                problem_dimensions (tuple[int, int]):
                    Tuple '(num_tasks, num_agents)'.

                task_matrix (np.ndarray):
                    Array of task locations in the form '[x_coordinate, y_coordinate]'.

                agent_matrix (np.ndarray):
                    Array of agent locations in the form '[x_coordinate, y_coordinate]'.

                compatibility_matrix (np.ndarray(bool)):
                    Boolean matrix describing task-agent compatibility. Rows correspond
                    to tasks and columns correspond to agents. A value of 'True' at
                    position '(i, j)' indicates that agent 'j' is capable of
                    executing task 'i'.

                Returns: assignment_list (list[tuple[int, int]]:)
                    List of '(agent_idx, task_id)' pairs representing the task
                    assigned to each agent.
        """
        """ FIRST VERSION: Homogeneous, single-agent tasks and Homogeneous robots"""
        # TODO
        assignment_list = []

        # Check if there is active tasks that need assignment 
        if task_locations.size == 0:
            self.logger.warning(f"Recived none pending tasks")
            return []  # Empty list

        # Step 1 Calculate discance between all compatible task:
        # Initialice matrix with inf distances
        distances_matrix =  np.full(compatibility_matrix.shape, np.inf, dtype=float)

        # Get indexes for compatible pairs 
        task_idx, agent_idx = np.where(compatibility_matrix)
        self.logger.debug(f"Compatible pairs: {[agent_idx,task_idx]}")

        # Calculate and save compatible pairs distances
        distances_matrix[task_idx, agent_idx] = np.linalg.norm(
            task_locations[task_idx] - agent_locations[agent_idx],
            axis=1
        )
        self.logger.debug(f"Distances: {distances_matrix}")

        # Step 2: Assign task to its closest agent

        # In the begining all task are available
        task_available = np.ones(distances_matrix.shape[0], dtype=bool)

        for _ in range(min(distances_matrix.shape)):
            t, a = np.unravel_index(np.argmin(distances_matrix), distances_matrix.shape)
            if np.isinf(distances_matrix[t, a]):
                break                   # no compatible pairs left
            assignment_list.append((int(a), int(t)))
            distances_matrix[t, :] = np.inf         # task taken
            distances_matrix[:, a] = np.inf         # agent taken

        self.logger.debug(f"Assignment_list: {assignment_list}")

        return assignment_list

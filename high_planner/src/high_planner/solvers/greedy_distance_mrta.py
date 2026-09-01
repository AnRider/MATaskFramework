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

        # Step 2: Assign agent to its closest task in order of apariences.

        # In the begining all task are available
        task_available = np.ones(distances_matrix.shape[0], dtype=bool)


        # Assign closest task to each agent in order
        for agent_idx in range(distances_matrix.shape[1]):

            agent_distances = distances_matrix[:, agent_idx]

            # Mask not available task as inf distance
            masked_distances = np.where(
                task_available,
                agent_distances,
                np.inf
            )
            self.logger.debug(f"Masked distances: {masked_distances}")

            # Check if there is any available and compatible task 
            if np.all(np.isinf(masked_distances)):
                continue

            # Assigne closest task
            task_idx = np.argmin(masked_distances)

            # Include pair in assigments list
            assignment_list.append((agent_idx, int(task_idx)))

            # Update task as not available
            task_available[task_idx] = False
        
        self.logger.debug(f"Assignment_list: {assignment_list}")
        
        return assignment_list

# IMPORTS
# external libraries
import numpy as np

# internal modules
from high_planner.solvers.greedy_distance_mrta import greedy_distance_mrta

# Example inputs:
#problem_dimensions = (5,2)
tasks = np.array([
    [0.0, 0.0],
    [5.0, 2.0],
    [10.0, 0.0],
    [3.0, 7.0]
])

agents = np.array([
    [1.0, 1.0],
    [6.0, 3.0],
    [8.0, 6.0]
])

compatibility = np.array([
    [True,  True,  False],
    [True,  True,  True ],
    [False, True,  True ],
    [True,  False, True ]
])

problem_dimensions = compatibility.shape

solver = greedy_distance_mrta()

solver.solve_task_allocation(problem_dimensions, tasks, agents, compatibility )


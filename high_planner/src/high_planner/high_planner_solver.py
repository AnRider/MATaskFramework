"""
High Planner Solver (MATA Solver)

This modulo is used as interface of a Multi Agent Task Allocatin Algorithm 
for its integration in the arquitecture.
"""


# IMPORTS
# internal modules
from high_planner.high_planner_data_base import *



class HighPlannerSolver():
    
    def __init__(self):
        pass

    def solve_task_allocation(self, problem : SolverProblem, solver_config : SolverConfig) -> SolverSolution:
        """ Call function for """
        
        plan : SolverSolution

        # Add algorithm call

        return plan



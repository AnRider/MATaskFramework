"""
High Planner Solver (MATA Solver)

This modulo is used as interface of a Multi Agent Task Allocatin Algorithm 
for its integration in the arquitecture.
"""


# IMPORTS
# external libraries
import logging
from pathlib import Path
from datetime import datetime
from sys import stdout

# internal modules
from high_planner.high_planner_data_base import *

# Logger constant configuration
# .../src/high_planner/logs
LOG_DIR = Path(__file__).resolve().parent.parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
LOG_FILE = LOG_DIR / f"high_planner_solver_{timestamp}.log"


class HighPlannerSolver():
    
    def __init__(self,
                get_logger = None,
                log_file = None):

        # Logger configuration
        if not log_file:
            # If no external log direction is provided, use logs folder inside module
            log_file = LOG_FILE
        if get_logger is not None:
            # Use logger provided by the derived class (e.g. ROS logger)
            self.logger = get_logger("high_planner.solver")
        else:
            # If no logger is provided, use Python's standard logging
            self.logger = logging.getLogger("high_planner.solver")
            logging.basicConfig(
                level=logging.DEBUG,
                format="[%(levelname)s] %(asctime)s - %(name)s: %(message)s",
                handlers=[
                    logging.StreamHandler(stdout),
                    logging.FileHandler(log_file)
                ]
            )

        self.logger.debug("Creating High Planner Solver instance")
        

    def solve_task_allocation(self, problem : SolverProblem, solver_config : SolverConfig) -> SolverSolution:
        """ Call function for """
        
        plan : SolverSolution

        # Add algorithm call

        return plan



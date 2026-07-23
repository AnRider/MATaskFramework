""" This file contains all data structures and data clases necessary for the high planner """

# IMPORTS
# standard libraries 
from dataclasses import dataclass, field

@dataclass
class PlannerAdapterConfig:
    """ Description of all info necessary for data adaption between mission information 
    and specific High Planner solver used """
    pass

@dataclass
class SolverConfig:
    """ Input configuration parameters for solver functionalities """
    pass

@dataclass 
class SolverProblem:
    """ Input parameters of specific High Planner solver used """
    pass

@dataclass 
class SolverSolution:
    """ Output parameters of specific High Planner solver used """
    pass
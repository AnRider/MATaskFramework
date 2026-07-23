""" This file contains all data structures and data clases necessary for the high planner """

# IMPORTS
# standard libraries 
from dataclasses import dataclass, field
from typing import Callable

@dataclass
class ParameterMapping:
    """ Mapping description for a parameter to another """
    target : str                                        # Name of the objetive parameter 
    source : str | None = None                          # Name of the objetc or parameter which info is used to give values to the target 
    value  : str | None = None                          # For solver configurations is posible to give constant values to target parameter
    adapter_method : str | Callable | None = None       # For non-direct conversion, an adapter method can be called: 
                                                        # target = HighPlannerAdapter."adapter_method"(source)


@dataclass
class PlannerAdapterConfig:
    """ Description of all info necessary for data adaption between mission information 
    and specific High Planner solver used, both inputs and outputs """
    solver_input  : list[ParameterMapping]               # List of input parameters for solver call and its adaptation methods
    solver_output : list[ParameterMapping]              # List of ouput parameters given by solver call and its adaptation methods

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
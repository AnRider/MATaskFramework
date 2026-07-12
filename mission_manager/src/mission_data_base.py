""" This file contains auxiliar data classes for the mission manager module """

# IMPORTS
# standard libraries 
from dataclasses import dataclass, field

# internal modules
from core.src.common.time_types import Time

@dataclass
class MissionProperties:
    """ Description of global mission constrains or parameters """
    mission_deadline : Time

@dataclass
class PlanningPolicy:
    """ Description of the events that trigger mission's replanning """
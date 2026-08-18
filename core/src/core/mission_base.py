""" Data structures used for global mission description """

# IMPORTS
# standard libraries 
from dataclasses import dataclass

# internal modules
from core.common.json_serializable import JsonSerializable

@dataclass
class MissionProperties(JsonSerializable):
    """ Description of global mission constrains or parameters """
    mission_deadline : float | None = None
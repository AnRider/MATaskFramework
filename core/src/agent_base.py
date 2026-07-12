""" 
This file contains all data structures and base data clases 
necessary for agent description. 
"""

# IMPORTS
# standard libraries 
from enum import Enum, auto
from dataclasses import dataclass, field


# ENUM DATA CLASSES
class AgentStatus(Enum):
    IDLE = auto()
    EXECUTING = auto()
    UNAVAILABLE = auto()
    FINISHED = auto()

# SECONDARY DATA CLASSES 
@dataclass
class AgentRuntimeState:
    """ Describes agent state during runtime or execution"""
    agent_status : AgentStatus = AgentStatus.IDLE
    current_task : int | None = None
    current_role : str | None = None

@dataclass
class AgentDescription:
    """ Description of parameters that model the agent"""
    model_name : str
    role_capacities : list[str] = field(default_factory=list) 

# MAIN DATA CLASS 
@dataclass
class AgentInstance:
    """Represents a agent, robot or human, within the mission.
    Stores the agent information and current state.
    """
    agent_id : int
    agent_runtime_state : AgentRuntimeState = field(default_factory=AgentRuntimeState)
    agent_description : AgentDescription = field(default_factory=AgentDescription)

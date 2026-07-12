""" 
This file contains all data structures and base data clases 
necessary for agent description. 
"""

# IMPORTS
# standard libraries 
from enum import Enum, auto
from dataclasses import dataclass, field

# internal modules


# ENUM DATA CLASSES
class AgentStatus(Enum):
    IDLE = auto()
    EXECUTING = auto()
    UNAVAILABLE = auto()
    FINISHED = auto()

# AUXILIAR DATA CLASSES 

# SECONDARY DATA CLASSES 
@dataclass
class AgentRuntimeState:
    current_task : int | None = None
    current_role : str | None = None

@dataclass
class AgentDescription:
    model_name : str
    role_capacities : list[str] = field(default_factory=list) 

# MAIN DATA CLASS 
@dataclass
class AgentInstance:
    agent_id : int
    agent_status : AgentStatus = AgentStatus.IDLE
    agent_runtime_state : AgentRuntimeState = field(default_factory=AgentRuntimeState)
    agent_description : AgentDescription = field(default_factory=AgentDescription)

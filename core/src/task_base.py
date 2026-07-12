# This file contains all data structures and base data clases 
# necessary for tasks description.

# IMPORTS
# standard libraries 
from enum import Enum, auto
from dataclasses import dataclass, field

# internal modules
from core.src.common.time_types import TimeWindow
from assigment_base import AgentAssigned

# ENUM DATA CLASSES
class TaskStatus(Enum):
    PENDING = auto()
    ASSIGNED = auto()
    FINISHED = auto()

class TaskOutcome(Enum):
    FAILRE = auto()
    SUCCESS = auto()
    INTERRUPTED = auto()
    REJECTED = auto()

# AUXILIAR DATA CLASSES 
@dataclass
class AgentRequirement:
    agent_role : str
    agent_quantity : int 
    
    def __post_init__(self):
        if self.agent_quantity <= 0:
            raise ValueError("agent_quantity must be > 0")

@dataclass
class TaskTries:
    current : int = 0
    maximun : int = 3

    def __post_init__(self):
        if self.maximun <= 0:
            raise ValueError("max tries must be > 0")
        if self.current < 0:
            raise ValueError("actual tries must be >= 0")


# SECONDARY DATA CLASSES 
@dataclass
class TaskExcecutionInfo:
    task_tries: TaskTries = field(default_factory=TaskTries)
    task_outcomes : list[TaskOutcome] = field(default_factory=list) 
    agent_assigned : list[AgentAssigned] = field(default_factory=list) 

@dataclass
class TaskDescription:
    model_name : str

# MAIN DATA CLASS 
@dataclass
class TaskInstance:
    task_id : int 
    task_status : TaskStatus = TaskStatus.PENDING
    task_time_window : TimeWindow
    agent_requirements : list[AgentRequirement] = field(default_factory=list)
    task_execution_info : TaskExcecutionInfo = field(default_factory=TaskExcecutionInfo)
    task_description : TaskDescription = field(default_factory=TaskDescription)


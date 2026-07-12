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
    role : str
    quantity : int 
    
    def __post_init__(self):
        if self.quantity <= 0:
            raise ValueError("agent quantity must be > 0")

# SECONDARY DATA CLASSES 
@dataclass
class TaskDescription:
    """ Description of parameters that model the task """
    model_name : str
    agent_requirements : list[AgentRequirement] = field(default_factory=list)

@dataclass
class TaskProperties:
    """ Task propieties like execution constrains or parameters, 
    specific for each task instance regadless of the task model """
    time_window : TimeWindow
    max_tries : int = 3

    def __post_init__(self):
        if self.max_tries <= 0:
            raise ValueError("max tries must be > 0")

@dataclass
class TaskRuntimeState:
    """ Describes task state during runtime or execution """
    task_status : TaskStatus = TaskStatus.PENDING
    outcomes : list[TaskOutcome] = field(default_factory=list)
    current_try : int = 0
    agent_assigned : list[AgentAssigned] = field(default_factory=list) 

    def __post_init__(self):
        if self.current_try < 0:
            raise ValueError("current try must be >= 0")

# MAIN DATA CLASS 
@dataclass
class TaskInstance:
    """ Represents a task within the mission.
    Stores the task information, current state and execution propieties.
    """
    task_id : int 
    task_description : TaskDescription = field(default_factory=TaskDescription)
    task_properties : TaskProperties = field(default_factory=TaskProperties)
    task_runtime_state : TaskRuntimeState = field(default_factory=TaskRuntimeState)

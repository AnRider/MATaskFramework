# IMPORTS
# standard libraries 
from enum import Enum, auto
from dataclasses import dataclass, field

# internal modules
from core.agent_base import AgentInstance
from core.task_base import TaskOutcome, TaskDescription

# AUXILIAR DATA CLASSES 
class Request(Enum):
    CREATE = auto()
    MODIFICATE = auto()

# SECONDARY DATA CLASSES
@dataclass 
class TaskRequest:
    operation: Request | None = None
    task_id : int = 0
    task_data: TaskDescription | None = None

@dataclass
class OutcomeUpdate:
    task_id : int = 0
    outcome : TaskOutcome | None = None

# MAIN DATA CLASS 
@dataclass
class AgentUpdate:
    agent_instance : AgentInstance = field(default_factory=AgentInstance) 
    task_request : TaskRequest | None = None
    outcome_update : OutcomeUpdate | None = None

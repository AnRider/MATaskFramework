# IMPORTS
# standard libraries 
from enum import Enum, auto
from dataclasses import dataclass

# internal modules
from core.agent_base import AgentRuntimeState
from core.task_base import TaskOutcome, TaskDescription
from core.common.json_serializable import JsonSerializable

# AUXILIAR DATA CLASSES 
class Request(Enum):
    CREATE = auto()
    MODIFICATE = auto()

# SECONDARY DATA CLASSES
@dataclass 
class TaskRequest(JsonSerializable):
    operation: Request | None = None
    task_id : int = 0
    task_data: TaskDescription | None = None

@dataclass
class OutcomeUpdate(JsonSerializable):
    task_id  : int                        # Task refered
    agent_id : int                        # Agent that send the outcome
    outcome  : TaskOutcome                # Task outcome  

# MAIN DATA CLASS 
@dataclass
class AgentUpdate(JsonSerializable):
    agent_id : int                        # Agent that send the update
    runtime_state : AgentRuntimeState     # Current state of agent


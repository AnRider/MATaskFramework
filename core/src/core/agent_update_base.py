# IMPORTS
# standard libraries 
from enum import Enum, auto
from dataclasses import dataclass, field

# internal modules
from core.agent_base import AgentRuntimeState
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
    task_id  : int                        # Task refered
    agent_id : int                        # Agent that send the outcome
    outcome  : TaskOutcome                # Task outcome  

# MAIN DATA CLASS 
@dataclass
class AgentUpdate:
    agent_id : int                        # Agent that send the update
    runtime_state : AgentRuntimeState     # Current state of agent

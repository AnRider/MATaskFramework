# IMPORTS
# standard libraries 
from enum import Enum, auto
from dataclasses import dataclass, asdict
import json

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

    # internal json transformation and destransformation funcions
    def to_json(self) -> str:
        return json.dumps(asdict(self))

    @classmethod
    def from_json(cls, data: str) -> "OutcomeUpdate":
        raw = json.loads(data)

        return cls(
            task_id = raw["task_id"],
            agent_id = raw["agent_id"],
            outcome = TaskOutcome(raw["outcome"])
        )

# MAIN DATA CLASS 
@dataclass
class AgentUpdate:
    agent_id : int                        # Agent that send the update
    runtime_state : AgentRuntimeState     # Current state of agent

    # internal json transformation and destransformation funcions
    def to_json(self) -> str:
        return json.dumps(asdict(self))

    @classmethod
    def from_json(cls, data: str) -> "AgentUpdate":
        raw = json.loads(data)

        return cls(
            agent_id=raw["agent_id"],
            runtime_state = AgentRuntimeState(**raw["runtime_state"])
        )

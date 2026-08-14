# This file contains all data structures and base data clases 
# necessary for tasks description.

# IMPORTS
# standard libraries 
from dataclasses import dataclass, field, asdict
import json


# internal modules
from core.task_base import TaskDescription, AgentAssigned

# AUXILIAR DATA CLASSES
# Additional task information in assignment
@dataclass
class AssignmentInfo:
    other_agent_assigned : list[AgentAssigned] | None = None

# Singular task assignment:
@dataclass 
class Assignment:
    task_id : int
    task_role : str = ""
    task_description : TaskDescription = field(default_factory=TaskDescription)
    task_assigment_info : AssignmentInfo = field(default_factory=AssignmentInfo)

    # internal json transformation and destransformation funcions
    def to_json(self) -> str:
        return json.dumps(asdict(self))

    @classmethod
    def from_json(cls, data: str) -> "Assignment":
        raw = json.loads(data)

        return cls(
            task_id = raw["task_id"],
            task_role = raw["task_role"],
            task_description = TaskDescription(**raw["task_description"]),
            task_assigment_info = AssignmentInfo(**raw["task_assigment_info"])
        )

# MAIN DATA CLASS 
# Agent assignment message structure
@dataclass
class AgentAssignment:
    agent_id : int
    assignment_queue : list[Assignment] = field(default_factory=Assignment)

    # internal json transformation and destransformation funcions
    def to_json(self) -> str:
        return json.dumps(asdict(self))
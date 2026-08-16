# This file contains all data structures and base data clases 
# necessary for tasks description.

# IMPORTS
# standard libraries 
from dataclasses import dataclass, field, asdict

# internal modules
from core.task_base import TaskDescription, AgentAssigned
from core.common.json_serializable import JsonSerializable

# AUXILIAR DATA CLASSES
# Additional task information in assignment
@dataclass
class AssignmentInfo(JsonSerializable):
    other_agent_assigned : list[AgentAssigned] | None = None

# Singular task assignment:
@dataclass 
class Assignment(JsonSerializable):
    task_id : int
    task_role : str = ""
    task_description : TaskDescription = field(default_factory=TaskDescription)
    task_assigment_info : AssignmentInfo | None = None


# MAIN DATA CLASS 
# Agent assignment message structure
@dataclass
class AgentAssignment(JsonSerializable):
    agent_id : int
    assignment_queue : list[Assignment] = field(default_factory=list)
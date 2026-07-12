# IMPORTS
# standard libraries 
from dataclasses import dataclass

# internal modules
from task_base import TaskDescription

# AUXILIAR DATA CLASSES 
@dataclass
class AgentAssigned:
    agent_id : int
    agent_role : str

# SECONDARY DATA CLASSES
@dataclass
class TaskAssigmentInfo:
    other_agent_assigned = list[AgentAssigned] | None = None

# MAIN DATA CLASS 
@dataclass 
class TaskAssigment:
    task_id : int
    task_role : str
    task_description : TaskDescription
    task_assigment_info = TaskAssigmentInfo



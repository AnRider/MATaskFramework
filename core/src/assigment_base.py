# IMPORTS
# standard libraries 
from dataclasses import dataclass

# internal modules
from task_base import TaskDescription

# AUXILIAR DATA CLASSES 
@dataclass
class AgentAssigned:
    agent_id : int | None = None
    agent_role : str 

    def is_assigned(self):
        if self.agent_id is None:
            return False
        else:
            return True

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



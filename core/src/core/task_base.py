# This file contains all data structures and base data clases 
# necessary for tasks description.

# IMPORTS
# standard libraries 
from enum import Enum, auto
from dataclasses import dataclass, field

# internal modules
from core.common.time_types import Time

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
    quantity : int = 1
    
    def __post_init__(self):
        if self.quantity <= 0:
            raise ValueError("agent quantity must be > 0")
        if len(self.role) == 0:
            raise ValueError("Empty role detected")

@dataclass
class AgentAssigned:
    agent_id : int | None = None
    agent_role : str | None = None

    def is_assigned(self):
        if self.agent_id is None:
            return False
        else:
            return True

@dataclass
class TaskAssigmentInfo:
    other_agent_assigned : list[AgentAssigned] | None = None

# SECONDARY DATA CLASSES 
@dataclass
class TaskDescription:
    """ Description of parameters that model the task """
    model_name : str = ""
    agent_requirements : list[AgentRequirement] = field(default_factory=list)

    def add_agent_requirement(self, new_role : str, role_quantity : int = 1):
        self.agent_requirements.append(AgentRequirement(new_role, role_quantity))

@dataclass
class TaskProperties:
    """ Task propieties like execution constrains or parameters, 
    specific for each task instance regadless of the task model """
    #time_window : TimeWindow
    deadline_time : float
    initial_time : float = 0.0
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
        
    def update_task_status(self, new_status : TaskStatus):
        if self.task_status is TaskStatus.FINISHED:
            raise ValueError("Can't change status of a finished task")
        else:
            self.task_status == new_status

    def add_outcome(self,new_outcome : TaskOutcome ):
        self.outcomes.append(new_outcome)

    def add_assigned_agent(self, agent_id : int, agent_role: str):
        agent = AgentAssigned(agent_id, agent_role)
        self.agent_assigned.append(agent)

    def clear_assigned_agents(self):
        self.agent_assigned.clear()

    def _increase_current_try(self):
        self.current_try += 1

# Task assigment:
@dataclass 
class TaskAssigment:
    task_id : int
    task_role : str
    task_description : TaskDescription
    task_assigment_info = TaskAssigmentInfo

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

    # Updates to task_runtime_state    
    def add_outcome(self, new_outcome : TaskOutcome):
        # Add outcome to list
        self.task_runtime_state.add_outcome(new_outcome)

        # Update task status depending on outcome type
        match new_outcome:
            case TaskOutcome.SUCCESS:
                self.task_runtime_state._increase_current_try()
                self.task_runtime_state.update_task_status(TaskStatus.FINISHED)
                
            case TaskOutcome.FAILRE:
                self.task_runtime_state._increase_current_try()
                if self.task_runtime_state >= self.task_properties.max_tries: 
                    self.task_runtime_state.update_task_status(TaskStatus.FINISHED)
                    self.task_runtime_state.clear_assigned_agents()
                else:
                    self.task_runtime_state._increase_current_try()
                    self.task_runtime_state.update_task_status(TaskStatus.PENDING)
                    self.task_runtime_state.clear_assigned_agents()

            case TaskOutcome.INTERRUPTED:
                self.task_runtime_state._increase_current_try()
                self.task_runtime_state.update_task_status(TaskStatus.PENDING)
                self.task_runtime_state.clear_assigned_agents()

            case TaskOutcome.REJECTED:
                self.task_runtime_state.task_status = TaskStatus.PENDING
    
    def assign_agent(self, agent_id : int, agent_role: str):
        self.task_runtime_state.task_status = TaskStatus.ASSIGNED
        self.task_runtime_state.add_assigned_agent(agent_id, agent_role)
        # TODO: fix for multi agent task 

    # Updates to task_description and propieties:
    def update_task_descripcion(self):
        pass # TODO

    def number_agent_required(self):
        pass # TODO
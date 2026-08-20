""" Data structures used for communication between modules within the architecture """

# IMPORTS
# standard libraries 
from dataclasses import dataclass, field
from enum import Enum

# internal modules
from core.common.json_serializable import JsonSerializable
from core.task_base import TaskInstance, TaskDescription, AgentAssigned, TaskOutcome
from core.agent_base import AgentInstance, AgentRuntimeState


""" ---- Assigment messages: High Planner -> Agent Plan Handlers --------- """
# Additional task information in assignment
@dataclass
class AssignmentInfo(JsonSerializable):
    other_agent_assigned : list[AgentAssigned] | None = None

# Singular task assignment:
@dataclass 
class TaskAssignment(JsonSerializable):
    task_id : int
    task_role : str = ""
    task_description : TaskDescription = field(default_factory=TaskDescription)
    task_assigment_info : AssignmentInfo | None = None

# Agent assignment message structure
@dataclass
class AgentAssignments(JsonSerializable):
    agent_id : int
    assignment_queue : list[TaskAssignment] = field(default_factory=list)

""" ---- Planning messages: Mission Manager -> High Planner ------------ """
@dataclass
class HighPlannerCall(JsonSerializable):
    mission_propieties : list
    task_list : list[TaskInstance]
    agent_list : list[AgentInstance]

""" ---- Updates messages: Agent Plan Handlers -> Mission Manager ----- """
@dataclass
class OutcomeUpdate(JsonSerializable):
    task_id  : int                        # Task refered
    agent_id : int                        # Agent that send the outcome
    outcome  : TaskOutcome                # Task outcome  

@dataclass
class AgentUpdate(JsonSerializable):
    agent_id : int                        # Agent that send the update
    runtime_state : AgentRuntimeState     # Current state of agent

""" ---- Task creation/modification request messages: XX -> Mission Manager ---------- """
# TODO. For task creation during runtime. Can be sent from agents and/or system/simulation
class Request(Enum): 
    CREATE = "CREATE"
    MODIFICATE = "MODIFICATE"

@dataclass 
class TaskRequest(JsonSerializable):
    operation: Request | None = None
    task_id : int = 0
    task_data: TaskDescription | None = None
""" 
This file contains all data structures and base data clases 
necessary for agent description. 
"""

# IMPORTS
# standard libraries 
from enum import Enum, auto
from dataclasses import dataclass, field, asdict
import json

# ENUM DATA CLASSES
class AgentStatus(str,Enum):
    IDLE = "IDLE"
    EXECUTING = "EXECUTING"
    UNAVAILABLE = "UNAVAILABLE"
    FINISHED = "FINISHED"

# SECONDARY DATA CLASSES 
@dataclass
class AgentRuntimeState:
    """ Describes agent state during runtime or execution"""
    agent_status : AgentStatus = AgentStatus.IDLE
    current_task : int | None = None
    current_role : str | None = None
    current_location : list = field(default_factory=lambda: [0.0, 0.0])

@dataclass
class AgentDescription:
    """ Description of parameters that model the agent"""
    model_name : str = ""
    role_capacities : list[str] = field(default_factory=list) 

    def add_agent_capacity(self, new_role : str):
        self.role_capacities.append(new_role)


# MAIN DATA CLASS 
@dataclass
class AgentInstance:
    """Represents a agent, robot or human, within the mission.
    Stores the agent information and current state.
    """
    agent_id : int
    agent_description : AgentDescription = field(default_factory=AgentDescription)
    agent_runtime_state : AgentRuntimeState = field(default_factory=AgentRuntimeState)

    # internal json transformation and destransformation funcions
    def to_json(self) -> str:
        return json.dumps(asdict(self))

    @classmethod
    def from_json(cls, data: str) -> "AgentInstance":
        raw = json.loads(data)

        return cls(
            agent_id=raw["agent_id"],
            agent_description = AgentDescription(**raw["agent_description"]),
            agent_runtime_state = AgentRuntimeState(**raw["agent_runtime_state"]),
        )
    
    def update_agent_state(self, new_state : AgentRuntimeState):
        """ Update agent instance with a different runtime state"""
        old_status : AgentStatus = self.agent_runtime_state.agent_status
        if old_status == AgentStatus.FINISHED:
            raise ValueError("Change state of a finished agent is not allowed")
        
        self.agent_runtime_state = new_state

    def update_assigned_task(self, task_id : int, task_role : str = ""):
        self.agent_runtime_state.agent_status = AgentStatus.EXECUTING
        self.agent_runtime_state.current_task = task_id
        self.agent_runtime_state.current_role = task_role

    def update_agent_status(self, new_status : AgentStatus):
        """ Change agent state depending on the new agente status """
        match new_status:
            case AgentStatus.IDLE:
                self.agent_runtime_state.agent_status = AgentStatus.IDLE
                self.agent_runtime_state.current_task = None
                self.agent_runtime_state.current_role = None
            case AgentStatus.EXECUTING:
                self.agent_runtime_state.agent_status = new_status

            case AgentStatus.UNAVAILABLE:
                self.agent_runtime_state.agent_status = new_status

            case AgentStatus.FINISHED:
                self.agent_runtime_state.agent_status = new_status
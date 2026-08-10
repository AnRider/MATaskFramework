""" This file contains auxiliar data classes for the mission manager module """

# IMPORTS
# standard libraries 
from dataclasses import dataclass, field, asdict
from copy import deepcopy
import json

# internal modules
from core.agent_base import AgentStatus, AgentRuntimeState
from core.agent_update_base import AgentUpdate
from core.task_base import TaskStatus

@dataclass
class MissionProperties:
    """ Description of global mission constrains or parameters """
    mission_deadline : float | None = None

    def to_json(self) -> str:
        return json.dumps(asdict(self))

@dataclass
class PlanningEvent:
    to_agent_status_list : list[AgentStatus] = field(default_factory=list) 
    from_agent_status_list : list[AgentStatus] = field(default_factory=list)   
    event_name : str = ""
        
    def match(self, update : AgentUpdate, 
                    old_agent_state : AgentRuntimeState) -> bool:
        old_agent_status = old_agent_state.agent_status
        new_agent_status = update.runtime_state.agent_status

        if (((old_agent_status in self.from_agent_status_list)) 
            and 
            (new_agent_status in self.to_agent_status_list)):
            return True
        else:
            return False

@dataclass
class PlanningPolicy:
    """ Description of the events that trigger mission's replanning """
    events_list : list[PlanningEvent] = field(default_factory=list)

    def check_planning_events(self,update : AgentUpdate, 
                              old_agent_state : AgentRuntimeState) -> bool :
        """ Check event list for matches to current situation """
        for event in self.events_list:
            event_matched = event.match(update, old_agent_state)
            if event_matched:
                return True
            
        return False
    
    def add_planning_event(self, event : PlanningEvent):
        self.events_list.append(deepcopy(event))
""" Auxiliar data structures for the mission manager module """

# IMPORTS
# standard libraries 
from dataclasses import dataclass, field
from copy import deepcopy

# internal modules
from core.agent_base import AgentStatus, AgentRuntimeState
from core.task_base import TaskStatus, TaskRuntimeState
from core.communication_base import AgentUpdate
from core.common.json_serializable import JsonSerializable

@dataclass
class PlanningEvent(JsonSerializable):
    to_agent_status_list : list[AgentStatus] = field(default_factory=list) 
    from_agent_status_list : list[AgentStatus] = field(default_factory = lambda: list(AgentStatus))   
    any_task_status : list[TaskStatus] = field(default_factory = lambda: list(TaskStatus))   
    event_name : str = ""
        
    def match(self, update : AgentUpdate, 
                    old_agent_state : AgentRuntimeState,
                    task_state_list: list[TaskRuntimeState]) -> bool:
        
        # Check Task list condition
        if not any(t.task_status in self.any_task_status for t in task_state_list):
            print('NO TASK WITH STATUS CONDITION')
            return False

        # Check agent event
        old_agent_status = old_agent_state.agent_status
        new_agent_status = update.runtime_state.agent_status

        if (((old_agent_status in self.from_agent_status_list)) 
            and 
            (new_agent_status in self.to_agent_status_list)):
            return True
        else:
            return False

@dataclass
class PlanningPolicy(JsonSerializable):
    """ Description of the events that trigger mission's replanning """
    events_list : list[PlanningEvent] = field(default_factory=list)

    def check_planning_events(self,update : AgentUpdate, 
                              old_agent_state : AgentRuntimeState,
                              task_state_list  ) -> bool :
        """ Check event list for matches to current situation """
        for event in self.events_list:
            event_matched = event.match(update, old_agent_state, task_state_list)
            if event_matched:
                return True
            
        return False
    
    def add_planning_event(self, event : PlanningEvent):
        self.events_list.append(deepcopy(event))
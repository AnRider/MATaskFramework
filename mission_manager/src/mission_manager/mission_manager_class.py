"""
Mission Manager module (MM)

The main function of this module is monitor and update the mission state,
both of tasks and agents in the system, and call the High Planner module 
to create a new mission plan.
"""

# IMPORTS
# standard libraries 
from dataclasses import field

# internal modules
from core.task_base import *
from core.agent_base import *
from core.agent_update_base import *
from mission_manager.mission_data_base import MissionProperties
from mission_manager.mission_data_base import PlanningPolicy

class MissionManager():
    """ Stores a list of tasks info and a list of agents info """

    def __init__(self):
        self.tasks_list : dict[ int : TaskInstance] = field(default_factory=dict)
        self.agents_list : dict[ int : AgentInstance] = field(default_factory=dict)
        self.mission_properties : MissionProperties = field(default_factory=MissionProperties)
        self.planning_policy : PlanningPolicy = field(default_factory=PlanningPolicy)

        self._next_task_id : int = 1

    # Comunications are implemented by derived clases or external adapters.

    # MAIN FUNCTIONALITIES ----------------
    def process_agent_update(self, agent_update : AgentUpdate):
        """ Main function of process an update message from an agent """

        agent_id = agent_update.agent_instance.agent_id
        old_state = self.agents_list[agent_id].agent_runtime_state 
        new_state = agent_update.agent_instance.agent_runtime_state
        
        # call_event = self.check_plan_policy()
        
        # If a task is newly assigned, update that task state
        if self.check_new_assigment(old_state, new_state):
            print("New task assigned")
            self.assign_task(agent_id = agent_id, task_id = new_state.current_task, agent_role = new_state.current_role)

            # TODO: check agents assigned == agent_required

        # if the message includes an outcome update - update lasy task finished
        if agent_update.outcome_update != None:
            self.receive_outcome(agent_update.outcome_update)

        # if the message includes a task request, excecute it
        if agent_update.task_request != None:
            self.process_task_request(agent_update.task_request)

        # Always update agents new state
        self.update_agent_state(new_state)

    def call_high_planner(self):
        # TODO
        pass    

    # SECUNDARY FUNCTIONALITIES ------------
    # Planning:
    def check_plan_policy():
        """ Checks the info received from agents and compare it to the 
        events that trigger replanning """
        # TODO 

    # Agent runtime state update:
    def update_agent_state(self, agent_id : int, new_agent_state : AgentRuntimeState):
        """ Update an agent state during runtime """
        agent_instance: AgentInstance = self.agents_list[agent_id]
        agent_instance.update_agent_state(new_agent_state) 

    def assign_task(self, task_id : int, agent_id : int,  agent_role : str ):
        """ Actualiza el estado de la tarea con el agente asignado """
        # TODO: comprobar no error en tareas multi agente
        task_instance: TaskInstance = self.tasks_list_list[task_id]
        task_instance.change_agent_assigned(agent_id, agent_role)

    def clear_task_assigments(self, task_id : int):
        task_instance: TaskInstance = self.tasks_list_list[task_id]
        task_instance.task_runtime_state.clear_assigned_agents()

    def receive_outcome(self, outcome_update : OutcomeUpdate):
        """ Function for processing outcomes updates """
        self.tasks_list[outcome_update.task_id].add_outcome(outcome_update.outcome)


    # Process task request
    def process_task_request(task_request : TaskRequest):
        pass # TODO
    
    def check_new_assigment(self, old_state : AgentRuntimeState, new_state : AgentRuntimeState):
        if new_state.current_task != old_state.current_task and new_state.agent_status == AgentStatus.EXECUTING:
            return True
        else:
            return False
  
    # Task list changes:
    def create_task(self, task : TaskInstance):
        """ Create a new task """
        task.task_id = self._next_task_id
        self.task_list[self._next_task_id] = task

        self._next_task_id += 1

    def modificate_task(self, task_id : int, new_task_description : TaskDescription, new_task_propieties : TaskProperties):
        """ Modificate a task description or propieties during runtime """
        # TODO
        task_instance: TaskInstance = self.tasks_list_list[task_id]
        task_instance.update_task_descripcion(new_task_description,new_task_propieties) 
        
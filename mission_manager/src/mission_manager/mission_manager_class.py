"""
Mission Manager module (MM)

The main function of this module is monitor and update the mission state,
both of tasks and agents in the system, and call the High Planner module 
to create a new mission plan.
"""

# IMPORTS
from copy import deepcopy
import logging
from pathlib import Path
from datetime import datetime
from sys import stdout
import yaml
from time import perf_counter_ns

# internal modules
from core.task_base import *
from core.agent_base import *
from core.communication_base import *
from core.mission_base import MissionProperties
from mission_manager.mission_manager_data_base import PlanningPolicy

# .../mission_manager/config
MM_CONFIG_PATH =  Path(__file__).resolve().parent.parent.parent / "config"


# Logger constant configuration
# .../src/mission_manager/
LOG_DIR = Path(__file__).resolve().parent.parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
LOG_FILE = LOG_DIR / f"mission_manager_{timestamp}.log"

class MissionManager():
    """ Stores a list of tasks info and a list of agents info """

    def __init__(self, initial_sceneario_path : str = None,      # scenario file direction
                  MM_config_file : str = "MM_default.yaml",
                  logger = None,
                  log_file = None):
        # Logger configuration
        if not log_file:
            # If no external log direction is provided, use logs folder inside module
            log_file = LOG_FILE
        if logger is not None:
            # Use logger provided by the derived class (e.g. ROS logger)
            self.logger = logger
        else:
            # If no logger is provided, use Python's standard logging
            self.logger = logging.getLogger("Mission Manager")
            logging.basicConfig(
                level=logging.DEBUG,
                format="[%(levelname)s] %(asctime)s - %(name)s: %(message)s",
                handlers=[
                    logging.StreamHandler(stdout),
                    logging.FileHandler(log_file)
                ]
            )

        self.logger.debug("Creating Mission Manager instance")
        
        self.mission_properties : MissionProperties = MissionProperties()
        self._planning_policy : PlanningPolicy = PlanningPolicy()
        self._next_task_id : int = 1
        self._tasks_list : dict[ int : TaskInstance] = {}
        self._agents_list : dict[ int : AgentInstance] = {}

        # In-flight replanning control :
        # The HP is called only when the planning policy detects a replanning event
        self._planning_in_flight = False      # True from request sent until HP response processed (prevents simultaneous replanning)
        self._replan_pending = False        # True if an event arrived during planning period or while a replan was in flight (groups events received close together into a single call)
        self._check_interval = 1
        
        # TODO Timeouts for RESERVED
        # if HP never answered -
        # Agent never confirmed is EXCECUTING


        # Metrics and computacional costs
        self._mon_n = 0
        self._replan_n = 0
        self._mon_sum = 0
        self._mon_max = 0

        # Process Initial Scenario parameter
        if initial_sceneario_path:
            with open(initial_sceneario_path, "r") as f:
                scenario_dict = yaml.safe_load(f)

            self._tasks_list = {task["task_id"] : TaskInstance.from_dict(task) 
                                for task in scenario_dict["tasks_list"]}
            self._agents_list = {agent["agent_id"] :AgentInstance.from_dict(agent) 
                                for agent in scenario_dict["agents_list"]}
            self.logger.info(f"Initial scenario : {initial_sceneario_path}, Num tasks: {len(self._tasks_list)}, Num agents: {len(self._agents_list)}")
            self.logger.debug(f"_tasks_list: {self._tasks_list}")
            self.logger.debug(f"_agents_list: {self._agents_list}")

        # Process MM configuration
        self.logger.debug(f"MM_config : {MM_config_file}")
        cfg_path = MM_CONFIG_PATH / MM_config_file
        with open(cfg_path) as file:
            MM_config = yaml.safe_load(file)

            # Process Planning Policy parameter in configuration
            self._planning_policy = PlanningPolicy.from_dict(MM_config["planning_policy"])
            self.logger.debug(f"Using Planning Policy : {self._planning_policy}")

        
        # Periodic timer for checking replanning conditions.
        # Groups events occurring within the same interval to avoid duplicate planner calls.
        self.planning_timer = self.create_timer(
            self._check_interval,                       # Check interval 
            self.planning_cycle,
            clock=self.get_clock()     
        )

        self.logger.info("MISSION_STARTING")


    # MAIN FUNCTIONALITIES ----------------
    def process_agent_update(self, agent_update : AgentUpdate):
        """ Main function of process an update message from an agent """  
        # Monitoring computational time metrics:
        start_mon = perf_counter_ns()
        self._mon_n += 1

        agent_id = agent_update.agent_id
        self.logger.debug(f"Processing update from agent {agent_id}")

        old_state = deepcopy(self._agents_list[agent_id].agent_runtime_state)
        new_state = agent_update.runtime_state
        task_state_list = [t.task_runtime_state for t in self._tasks_list.values()]
        
        # If a task is newly assigned, update that task state
        if self.check_new_assigment(old_state, new_state):
            task_assigned = new_state.current_task
            role_assigned = new_state.current_role
            self.assign_agent2task(agent_id = agent_id, task_id = task_assigned, agent_role = role_assigned)
            self.logger.info(f"Task {task_assigned} has been assigned to agent {agent_id} with role {role_assigned}")
            # TODO: check agents assigned == agent_required

        # Always update agents new state
        self.update_agent_state(agent_id, new_state)

        # Check planning events last so info is already updated for calling High Planner
        plan_event = self._planning_policy.check_planning_events(agent_update, old_state, task_state_list)

        # Only change if positive
        if plan_event:
            self._replan_pending = True

        mon_t = (perf_counter_ns() - start_mon) / 1e6
        self._mon_sum += mon_t
        self._mon_max = max(self._mon_max, mon_t)
        
            
    # Process outcome update
    def process_outcome_update(self, outcome_update : OutcomeUpdate):
        """ Function for processing outcomes updates """
        task_id = outcome_update.task_id
        self.logger.debug(f"Processing outcome update for task {task_id}")

        self._tasks_list[task_id].add_outcome(outcome_update.outcome)           # Adds outcome and changes task status accordingly

        if self.all_tasks_finished():
            self.finish_mission()

        self.logger.debug(f"Updated task info: {self._tasks_list[task_id]}")

    # Process task request
    def process_task_request(task_request : TaskRequest):
        pass # TODO

    def process_assignment_plan(self, plan_id: int, plan: list[AgentAssignments]):
        """ Commit the plan : mark its tasks and agents as reserved
        (unable to be assigned in the next plan) and mark the planning as finished. """
        self.logger.info(f"Reserving tasks and agents of plan {plan_id}")

        for agent_assignments in plan:
            agent = self._agents_list[agent_assignments.agent_id]
            agent.agent_runtime_state.agent_status = AgentStatus.RESERVED

            for task_assignment in agent_assignments.assignment_queue:
                task = self._tasks_list[task_assignment.task_id]

                if task.task_runtime_state.task_status != TaskStatus.PENDING:
                    self.logger.error(
                        f"INVARIANT VIOLATION: task {task_assignment.task_id} assigned while "
                        f"{task.task_runtime_state.task_status}")
                    
                task.task_runtime_state.task_status = TaskStatus.RESERVED
        
        # Release the planning lock: allows a new replanning now that the plan is committed
        self._planning_in_flight = False
        self.logger.info(f"Final lists: \n{self._tasks_summary()} \n{self._agents_summary()}")

    # SECUNDARY FUNCTIONALITIES ------------
    # Comunication functions:
    # Comunications are implemented by derived clases or external adapters.
    def call_high_planner(self):
        """ Send comunication to high planner.
            Comunications are implemented by derived clases """
        pass    

    def receive_agent_update(self):
        """ Receive update message of agent's runtime state.
            Comunications are implemented by derived clases """
        pass

    def receive_outcome_update (self, outcome_update : OutcomeUpdate):
        """ Receive outcome update message.
            Comunications are implemented by derived clases """
        pass

    def receive_task_request(self):
        """ Receive task creation / modification request.
            Comunications are implemented by derived clases """
        pass

    def receive_agent_assignments(self):
        """ Receive assigment sent from High Planner.
            Comunications are implemented by derived clases """
        pass

    # Planning: (NO USED)
    def check_plan_policy(self, update : AgentUpdate, 
                               old_agent_state : AgentRuntimeState,
                               task_state_list : list[TaskRuntimeState]):
        """ Checks the info received from agents and compare it to the 
        events that trigger replanning """
        if self._planning_policy.check_planning_events(update, old_agent_state, task_state_list):
            self.call_high_planner()

    def planning_cycle(self):
        """ Periodic check: launches a replanning if one is pending and the planner is free. """
        if not self._replan_pending:
            return

        # Planner busy: keep the pending flag, it will be retried in the next cycle
        if self._planning_in_flight:
            return

        self._replan_pending = False
        self._planning_in_flight = True      # Yhis falg is released when the plan is received and committed
        self._replan_n += 1
        self.logger.info(f"High Planner Call (replan {self._replan_n})")

        prep_start = perf_counter_ns()

        self.call_high_planner()

        # Computational cost of sending the high planner call message
        self.logger.info(f"call_ms : {(perf_counter_ns() - prep_start) / 1e6}")
    
    # Agent runtime state update:
    def update_agent_state(self, agent_id : int, new_agent_state : AgentRuntimeState):
        """ Update an agent state during runtime """
        agent_instance: AgentInstance = self._agents_list[agent_id]
        agent_instance.update_agent_state(new_agent_state) 

    def assign_agent2task(self, task_id : int, agent_id : int,  agent_role : str ):
        """ Actualiza el estado de la tarea con el agente asignado """
        # TODO: comprobar no error en tareas multi agente
        task_instance: TaskInstance = self._tasks_list[task_id]
        task_instance.assign_agent(agent_id, agent_role)

    def clear_task_assigments(self, task_id : int):
        task_instance: TaskInstance = self._tasks_list_list[task_id]
        task_instance.task_runtime_state.clear_assigned_agents()
    
    def check_new_assigment(self, old_state : AgentRuntimeState, new_state : AgentRuntimeState):
        self.logger.debug(f"current_task {old_state.current_task}, new: {new_state.current_task} ")
        new_task_id = new_state.current_task
        old_task_id = old_state.current_task

        if (new_task_id is not None) and (new_task_id != old_task_id):
            return True
        else:
            return False

    # Global mission related:
    # Finish mission
    def finish_mission(self):
        self.logger.info(f"MISSION_ENDING : \n" \
                         f"task list: \n{self._tasks_summary()}\n ------ \n" \
                         f"agent list: \n{self._agents_summary()}" \
                         f"NUM_REPLAN : {self._replan_n} \n"\
                         f"MONITOR_COST n={self._mon_n} mean_ms={self._mon_sum/self._mon_n:.5f} " \
                         f"max_ms={self._mon_max:.5f} total_ms={self._mon_sum:.5f}")
        self.shut_down_system()


    def shut_down_system(self):
        # Additional clean shut down when mission has finished
        self.logger.info("Shutting down system")
        
    
    def all_tasks_finished(self):
        return all(task.task_runtime_state.task_status in (TaskStatus.FINISHED) for task in self._tasks_list.values())
            
    # Task list changes:
    def create_task(self, description : TaskDescription, properties : TaskProperties):
        """ Create a new task """
        task = TaskInstance(self._next_task_id, description, properties)
        self._tasks_list[self._next_task_id] = task
        self._next_task_id += 1

    def modificate_task(self, task_id : int, new_task_description : TaskDescription, new_task_propieties : TaskProperties):
        """ Modificate a task description or propieties during runtime """
        # TODO
        task_instance: TaskInstance = self._tasks_list_list[task_id]
        task_instance.update_task_descripcion(new_task_description,new_task_propieties) 
        
    # Agent list:
    def add_agent(self,agent : AgentInstance):
        """ Create a new agent """
        self._agents_list[agent.agent_id] = deepcopy(agent)

    # Internal class methods
    def __repr__(self) -> str:
        lines = []

        for name, value in self.__dict__.items():
            if isinstance(value, dict):
                items = ",\n        ".join(
                    f"{k!r}: {v!r}"
                    for k, v in value.items()
                )
                value_repr = "{\n        " + items + "\n    }"
            else:
                value_repr = repr(value)

            lines.append(f"    {name}={value_repr}")

        return f"{self.__class__.__name__}(\n" + ",\n".join(lines) + "\n)"
        
        __str__ = __repr__

    def print_agents(self, agent_id = None):
        """ Print all info of a agent in Mission Manager list.
        Print all list if no id specified """
        if  agent_id is None:
            print(self._agents_list)
        else: 
            print(self._agents_list[agent_id])

    def print_tasks(self, task_id : int | None = None):
        """ Print all info of a task in Mission Manager list.
        Print all list if no id specified """
        if  task_id is None:
            print(self._tasks_list)
        else: 
            print(self._tasks_list[task_id])

    def _tasks_summary(self):
        summary = ""

        for task_id, task in self._tasks_list.items():
            summary += (
                f"Task {task_id}: "
                f"   status={task.task_runtime_state.task_status.value}, "
                f"   outcomes={[o.value for o in task.task_runtime_state.outcomes]}, "
                f"   tries={task.task_runtime_state.current_try}\n"
            )

        return summary

    def _agents_summary(self):
        summary = ""

        for agent_id, agent in self._agents_list.items():
            summary += (
                f"Agent {agent_id}: "
                f"   status={agent.agent_runtime_state.agent_status.value}\n"
            )

        return summary
    
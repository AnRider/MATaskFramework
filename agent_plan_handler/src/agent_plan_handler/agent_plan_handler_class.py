"""
Agent Plan Handler (APH)

This module works as interface for an agent to receive the tasks assigned
and also process the action steps to complete a task, using behaviour trees
and making calls to low level controllers.

Each agent has its own posible actions and parameters so this class defines
 the general parent class with the main functionalities.
"""
# IMPORTS
# standard libraries 
from py_trees.trees import BehaviourTree
from copy import deepcopy
import logging
from pathlib import Path
from datetime import datetime
from sys import stdout

# internal modules
from core.agent_base import *
from core.task_base import TaskOutcome
from core.communication_base import AgentAssignments, TaskAssignment, AgentUpdate, OutcomeUpdate
from agent_plan_handler.behaviour_trees.root_tree import create_root_tree

# Logger constant configuration
# .../src/mission_manager/
LOG_DIR = Path(__file__).resolve().parent.parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")



class AgentPlanHandler:
    def __init__(self, description : AgentDescription, agent_id : int | None = None,
                logger = None,
                log_file = None):
        """ """
        # Decide agent id
        if agent_id is None:
            id = self.get_agent_id()
        else:
            id = agent_id

        # Logger configuration
        if not log_file:
            # If no external log direction is provided, use logs folder inside module
            LOG_FILE = LOG_DIR / f"agent_plan_handler_{id}_{timestamp}.log"
            log_file = LOG_FILE
            
        if logger is not None:
            # Use logger provided by the derived class (e.g. ROS logger)
            self.logger = logger
        else:
            # If no logger is provided, use Python's standard logging
            self.logger = logging.getLogger(f"Agent Plan Handler {agent_id}")
            logging.basicConfig(
                level=logging.DEBUG,
                format="[%(levelname)s] %(asctime)s - %(name)s: %(message)s",
                handlers=[
                    logging.StreamHandler(stdout),
                    logging.FileHandler(log_file)
                ]
            )
        
        # Create Agent Instance:
        # Initial runtime state is IDLE
        self.agent_instance = AgentInstance(agent_id = id, agent_description = description)

        #Start with empty task assigned queue:
        self.task_assignment_queue : list[TaskAssignment] = [] 

        self.current_task_assigned : TaskAssignment | None = None

        self.BT = self.create_behaviour_tree()

        self.logger.info(f"Agent Plan Handler {id} instanciated")


    # Internal functions for creating and processing messages for external communication
    def get_agent_id(self):
        """ Funtion for asking Mission Manager to assign a new agent id"""
        pass    # TODO

    def notify_state_update(self):
        state_update = self.create_state_update()
        self.send_state_update(state_update)
        self.logger.debug(f"Notifing state update: {state_update}")
        return state_update

    def create_state_update(self) -> AgentUpdate :
        """Funtion for creation of update message"""
        agent_id = self.agent_instance.agent_id
        agent_state = deepcopy(self.agent_instance.agent_runtime_state)

        update = AgentUpdate(agent_id, agent_state )

        return update

    def create_outcome_update(self, task_id : int, outcome : TaskOutcome):
        """ Process new outcome of current task """
        agent_id = self.agent_instance.agent_id
        outcome_update = OutcomeUpdate(task_id, agent_id, outcome)

        return outcome_update

    def finnish_task(self, outcome : TaskOutcome):
        # Save task finished
        task_id = self.agent_instance.agent_runtime_state.current_task
        self.logger.info(f'Finnishing task {task_id} with outcome {outcome.value}')
        if task_id is None:
            raise RuntimeError("Cannot finish task: no current task assigned")

        self.logger.info(f"TASK_FINISHED : agent_id={self.agent_instance.agent_id} " \
                             f"task_id={task_id} outcome={outcome.value}")

        # Return agent state to IDLE
        self.clear_current_task()

        # Create update message with task outcome
        outcome_up = self.create_outcome_update(task_id, outcome)

        # Send outcome update 
        self.send_task_outcome(outcome_up)

    def process_agent_assignments(self, agent_assignments : AgentAssignments):
        """ Process agent assigment message """
        if agent_assignments.agent_id == self.agent_instance.agent_id:
            # For now receive a new assigment means discard old queue
            self.task_assignment_queue : list[TaskAssignment] = agent_assignments.assignment_queue
            self.logger.debug(f"Received new assignment: {agent_assignments.assignment_queue}")

        pass    # Ignore the message if agent is not the intended recipient

    # Specified communication functions are defined in derived clases:
    def send_state_update(self, state_update : AgentUpdate):
        """ Send agent's runtime state to Mission Manager.
            Comunications are implemented by derived clases """
        pass

    def send_task_outcome(self, outcome_update : OutcomeUpdate):
        """ Send task outcome to Mission Manager.
            Comunications are implemented by derived clases """
        pass

    def receive_assigments(self):
        """ Receive Agent assigments from High Planner.
            Comunications are implemented by derived clases """
        pass

    # MAIN FUNCTIONALITY
    def create_behaviour_tree(self):
        """ Create the agent BT as a Behaviour Tree """
        root = create_root_tree(self)
        return BehaviourTree(root)

    def clear_current_task(self):
        self.agent_instance.agent_runtime_state.current_task = None
        self.agent_instance.agent_runtime_state.current_role = None
        self.agent_instance.agent_runtime_state.agent_status = AgentStatus.IDLE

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
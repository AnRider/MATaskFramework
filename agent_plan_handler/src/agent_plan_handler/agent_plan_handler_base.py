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

# internal modules
from core.agent_base import *
from core.task_base import TaskOutcome
from core.communication_base import AgentAssignment, Assignment, AgentUpdate, OutcomeUpdate
from agent_plan_handler.behaviour_trees.root_tree import create_root_tree

class AgentPlanHandler:
    def __init__(self, description : AgentDescription, agent_id : int | None = None ):
        """ """
        # Decide agent id
        if agent_id is None:
            id = self.get_agent_id()
        else:
            id = agent_id

        # Create Agent Instance:
        # Initial runtime state is IDLE
        self.agent_instance = AgentInstance(agent_id = id, agent_description = description)

        #Start with empty task assigned queue:
        self.task_assigment_queue : list[Assignment] = [] 

        self.current_task_assigned : Assignment | None = None

        self.BT = self.create_behaviour_tree()


    # Internal functions for creating and processing messages for external communication
    def get_agent_id(self):
        """ Funtion for asking Mission Manager to assign a new agent id"""
        pass    # TODO

    def create_update(self, outcome_update : OutcomeUpdate | None = None) -> AgentUpdate :
        """Funtion for creation of update message"""
        update = AgentUpdate(agent_instance = self.agent_instance, outcome_update = outcome_update)

        return update

    def create_outcome_update(self, task : int, outcome : TaskOutcome):
        """ Process new outcome of current task """
        outcome_update = OutcomeUpdate(task_id = task, outcome=outcome)

        return outcome_update

    def finnish_task(self, outcome : TaskOutcome):
        # Save task finished
        task = self.agent_instance.agent_runtime_state.current_task

        # Return agent state to IDLE
        self.clear_current_task()

        # Create update message with task outcome
        outcome_up = self.create_outcome_update(task,outcome)
        up = self.create_update(outcome_up)

        # Send update 
        self.sent_update(up)

    def process_task_assigment(self, assigment : AgentAssignment ):
        """ Process assigment queue message """
        # For now receive a new assigment means discard old queue
        self.task_assigment_queue = assigment.assignment_queue

    # Specified communication functions are defined in derived clases:
    def sent_update(self, update : AgentUpdate):
        # Missing the communication functions, it should be specified in derived class
        print("Update sended")
        #print(update)
        pass


    def receive_task_assigment(self, agent_assigment):
        print("Received task assigment")

        # Missing the communication functions, it should be specified in derived class

        self.process_task_assigment(agent_assigment)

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
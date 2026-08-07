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

# internal modules
from core.agent_base import *
from core.agent_update_base import *
from core.task_base import TaskAssigment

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
        self.task_assigment_queue : list[TaskAssigment] = [] 

        self._len_assigment_queue : int = 0

        self.current_task_assigned : TaskAssigment | None = None
        # Update Mission Manager of new agent:

    # Internal functions for creating and processing messages for external communication
    def get_agent_id(self):
        """ Funtion for asking Mission Manager to assign a new agent id"""
        pass    # TODO

    def create_update(self, outcome_update : OutcomeUpdate | None = None) -> AgentUpdate :
        """Funtion for creation of update message"""
        update = AgentUpdate(agent_instance = self.agent_instance, outcome_update = outcome_update)

        return update

    def process_task_outcome(self, outcome : TaskOutcome):
        """ Process new outcome of current task """
        task = self.agent_instance.agent_runtime_state.current_task

        outcome_update = OutcomeUpdate(task_id = task, outcome=outcome)

        # When oucome received always sent an update to MM
        self.sent_update(outcome_update)

        self.clear_current_task()

    def process_task_assigment(self, assigments : list[TaskAssigment] ):
        """ Process assigment queue message """
        # For now receive a new assigment means discard old queue
        self.task_assigment_queue[:] = assigments

        self.execute_plan()

    # Specified communication functions are defined in derived clases:
    def sent_update(self, outcome_update : OutcomeUpdate | None = None):
        update_msg = self.create_update(outcome_update)
        print(update_msg)
        # Missing the communication functions, it should be specified in derived class

        print("Update sended")
        pass

    def receive_task_outcome(self):
        # Needed only if outcome comes externaly
        pass

    def receive_task_assigment(self, assigments : list[TaskAssigment]):
        print("Received task assigment")

        # Missing the communication functions, it should be specified in derived class

        self.process_task_assigment(assigments)

    # MAIN FUNCTIONALITY
    def execute_plan(self):
        """ """
        #TODO

        pass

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
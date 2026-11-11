# IMPORTS
# Avoid circular imports by importing AgentPlanHandler only during type checking
from __future__ import annotations
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from agent_plan_handler.agent_plan_handler_class import AgentPlanHandler

# standard libraries 
import py_trees
import random



class SimMovement(py_trees.behaviour.Behaviour):

    def __init__(self, agent_plan_handler):
        super().__init__("SimMovement")
        self.aph : AgentPlanHandler = agent_plan_handler

    def update(self):
        task_loc = self.aph.current_task_assigned.task_description.location

        # TODO: add duration to movement, right now is instantaneous

        # Update agent position
        self.aph.agent_instance.agent_runtime_state.current_location = task_loc
        print(f"Agent {self.aph.agent_instance.agent_id} going to task {self.aph.current_task_assigned.task_id}"\
                        f" in location {task_loc}")

        # Send update to MM
        self.aph.notify_state_update()

        return py_trees.common.Status.SUCCESS

class SimFixedDuration(py_trees.behaviour.Behaviour):

    def __init__(self, duration : int = 10):
        super().__init__("SimFixedDuration")
        self.duration = duration
        self.timer = 0
        
    def initialise(self):
        # Reset timer each tree iteration
        self.timer = 0

    def update(self):
        #print("Doing task execution")

        # Simulate task duration
        if self.timer < self.duration:
            self.timer += 1
            return py_trees.common.Status.RUNNING

        else:
            return py_trees.common.Status.SUCCESS

class SimProbOutcome(py_trees.behaviour.Behaviour):

    def __init__(self, p_success : float = 0.8):
        super().__init__("SimProbOutcome")
        self.p_success = p_success

    def update(self):
        # Simulate task result
        result = random.random() < self.p_success

        if result is True:
            return py_trees.common.Status.SUCCESS
        else:
            return py_trees.common.Status.FAILURE


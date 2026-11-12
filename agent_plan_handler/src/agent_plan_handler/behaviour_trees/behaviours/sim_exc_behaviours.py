# IMPORTS
# Avoid circular imports by importing AgentPlanHandler only during type checking
from __future__ import annotations
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from agent_plan_handler.agent_plan_handler_class import AgentPlanHandler

# standard libraries 
import py_trees
import random
from math import dist
from rclpy.node import Node


class TimedBehaviour(py_trees.behaviour.Behaviour):
    def __init__(self, name, agent_plan_handler, duration: float = 0.0):
        super().__init__(name)

        if not isinstance(agent_plan_handler, Node):
            raise TypeError(f"{name}: expected the ROS node, got {type(agent_plan_handler)}")
        
        self.node = agent_plan_handler
        self.duration = duration
        self.timer = None
        self.done = False
 
    def initialise(self):
        self.done = False
        self.timer = self.node.create_timer(max(self.duration, 0.001), self._on_timeout)
 
    # Internal function for timer
    def _on_timeout(self):
        self.done = True
        self.timer.cancel()      
 
    def update(self):
        if not self.done:
            return py_trees.common.Status.RUNNING
        return py_trees.common.Status.SUCCESS
 
    def terminate(self, new_status):
        if self.timer is not None:
            self.node.destroy_timer(self.timer)
            self.timer = None
 
 
class SimMovement(TimedBehaviour):
 
    def __init__(self, agent_plan_handler, speed: float = 4.0):
        super().__init__("SimMovement", agent_plan_handler)
        self.aph: AgentPlanHandler = agent_plan_handler
        self.speed = speed       # m/s
        self.target = None
 
    def initialise(self):
        agent = self.aph.agent_instance
        task = self.aph.current_task_assigned
        self.target = task.task_description.location
 
        # Straight-line travel time
        self.duration = dist(agent.agent_runtime_state.current_location, self.target) / self.speed
        print(f"Agent {agent.agent_id} going to task {task.task_id} in location {self.target}")
        super().initialise()
 
    def update(self):
        status = super().update()
        if status == py_trees.common.Status.SUCCESS:
            # Arrived: update position and notify MM
            self.aph.agent_instance.agent_runtime_state.current_location = self.target
            self.aph.notify_state_update()
        return status
 
class SimFixedDuration(TimedBehaviour):
 
    def __init__(self, agent_plan_handler, duration: float = 4):
        super().__init__("SimFixedDuration", agent_plan_handler, duration)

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


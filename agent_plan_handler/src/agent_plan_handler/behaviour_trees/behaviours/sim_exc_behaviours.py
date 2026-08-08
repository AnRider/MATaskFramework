# IMPORTS
# standard libraries 
import py_trees
import random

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


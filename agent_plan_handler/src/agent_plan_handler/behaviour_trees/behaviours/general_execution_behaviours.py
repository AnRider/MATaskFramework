import py_trees

import random

class GoToTask(py_trees.behaviour.Behaviour):

    def __init__(self):
        super().__init__("GoToTask")

    def update(self):
        print("Going to task")
        # TODO
        return py_trees.common.Status.SUCCESS


class SimulateTaskExecution(py_trees.behaviour.Behaviour):

    def __init__(self, max_duration : int = 100, p_success : float = 0.8):
        super().__init__("SimulateTaskExecution")
        self.timer = 0
        self.max_duration = max_duration
        self.p_success = p_success

    def update(self):
        print("Doing task execution")

        # Simulate task duration
        if self.timer < self.max_duration:
            self.timer += 1
            return py_trees.common.Status.RUNNING

        else:
            # Simulate task result
            result = random.random() < self.p_success

            if result is True:
                return py_trees.common.Status.SUCCESS
            else:
                return py_trees.common.Status.FAILURE



# IMPORTS
# standard libraries 
import py_trees

class GoToTask(py_trees.behaviour.Behaviour):

    def __init__(self):
        super().__init__("GoToTask")

    def update(self):
        print("Going to task")
        # TODO
        return py_trees.common.Status.SUCCESS


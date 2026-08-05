import py_trees 
from py_trees.common import Status

class TryFinally(py_trees.composites.Composite):

    def __init__(self):
        self.phase : str = "try"
        self.try_result : Status | None = None
        super().__init__("TryFinally")


    def tick(self):

        if self.phase == "try":

            status = self.children[0].tick()

            # Do nothing while running
            if status == Status.RUNNING:
                return Status.RUNNING

            # When "try" node finished, save the result and excecute "finally" node
            self.try_result = status
            self.phase = "finally"

        else:
            status = self.children[1].tick()

            if status == Status.RUNNING:
                return Status.RUNNING

        # Return status from "try" node
        return self.try_result
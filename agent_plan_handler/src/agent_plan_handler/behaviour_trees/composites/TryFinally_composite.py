import py_trees 
from py_trees.common import Status

class TryFinally(py_trees.composites.Composite):

    def __init__(self):
        self.phase : str = "try"
        self.try_result = None
        name = "TryFinally"
        super().__init__(name)

        self.blackboard = self.attach_blackboard_client(name=name)

        self.blackboard.register_key(
            key="try_result",
            access=py_trees.common.Access.WRITE
        )


    def tick(self):
        # Run 'try' branch until result        
        if self.phase == "try":
            #print("Ticking try")
            for node in self.children[0].tick():
                yield node

            if self.children[0].status == Status.RUNNING:
                self.status = Status.RUNNING
                yield self
                return

            self.try_result = self.children[0].status
            self.blackboard.try_result = self.try_result
            self.phase = "finally"

        # After 'try' branch, run 'finally' branch regardless of 'try' result
        #print("Ticking finally")
        for node in self.children[1].tick():
            yield node

        if self.children[1].status == Status.RUNNING:
            self.status = Status.RUNNING
            yield self
            return

        # Return 'try' result
        self.status = self.try_result

        # Reinicialize 'phase' for next iteration.
        self.phase = "try"

        return
        

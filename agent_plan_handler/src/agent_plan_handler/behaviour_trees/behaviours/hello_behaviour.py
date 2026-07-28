import py_trees

class Hello(py_trees.behaviour.Behaviour):

    def __init__(self):
        super().__init__("Hello")

    def update(self):
        print("Hello")
        return py_trees.common.Status.SUCCESS
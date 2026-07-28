import py_trees 

from agent_plan_handler.behaviour_trees.behaviours import hello_behaviour

def create_root_tree():

    root = py_trees.composites.Sequence(
        name="Root",
        memory=True
    )

    root.add_child(hello_behaviour.Hello())

    return py_trees.trees.BehaviourTree(root)


def print_tree(tree : py_trees.trees.BehaviourTree):
    print(py_trees.display.unicode_tree(tree.root))

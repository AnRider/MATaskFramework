from agent_plan_handler.behaviour_trees.root_tree import create_root_tree, print_tree

tree = create_root_tree()

print_tree(tree)

tree.tick()
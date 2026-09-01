""" ROS2 interface for the Agent Plan Handler """
# IMPORTS
# standard libraries 
import rclpy
from rclpy.node import Node
from py_trees_ros.trees import BehaviourTree
from argparse import ArgumentParser


# internal modules
from agent_plan_handler.agent_plan_handler_class import AgentPlanHandler
from core.agent_base import AgentDescription
from agent_plan_handler.behaviour_trees.root_tree import create_root_tree
from core.communication_base import (AgentUpdate,                           # Internal data structures
                                     OutcomeUpdate,             
                                     AgentAssignments, 
                                     TaskAssignment)     
from interfaces.msg import (AgentAssignment as AgentAssignmentMsg,          # Custom ROS messages
                            AgentUpdate as AgentUpdateMsg, 
                            OutcomeUpdate as OutcomeUpdateMsg,
                            )

class AgentPlanHandlerNode(AgentPlanHandler,Node):
    def __init__(self, description : AgentDescription, agent_id : int ):

        # Decide agent id
        if agent_id is None:
            id = self.get_agent_id()    # TODO
        else:
            id = agent_id

        self.logger = rclpy.logging.get_logger(f"Agent Plan Handler {id}")
        AgentPlanHandler.__init__(self, description, agent_id = id, logger = self.logger)

        node_name = f"agent_plan_handler_{id}"
        Node.__init__(self, node_name)

        # Publisher for the agent's state updates to the Mission Manager
        self.state_update_publisher = self.create_publisher(
            msg_type=AgentUpdateMsg, 
            topic='agents_state_update', 
            qos_profile=100)

        # Publisher for the agent's state updates to the Mission Manager
        self.outcome_update_publisher = self.create_publisher(
            msg_type=OutcomeUpdateMsg, 
            topic='task_outcome_update', 
            qos_profile=20)

        # Subcription to agent assignments topic published by High Planner
        self.agent_update_subscription = self.create_subscription(
            msg_type=AgentAssignmentMsg,
            topic="agent_assignments",
            callback=self.receive_assigments,
            qos_profile=50)

        # Start the Behaviour Tree with automatic periodic ROS ticking
        self.BT.setup(node = self)

        self.period_ms = 100    #TODO Make it configurable

        self.BT.tick_tock(period_ms=self.period_ms)

        self.logger.debug(f"Started Behaviour Tree with {self.period_ms} ms period")

    # 
    def create_behaviour_tree(self):
        """ Create the agent BT as a ROS Behaviour Tree. """
        self.logger.debug("Creating ROS Behaviour Tree Root")
        root = create_root_tree(self)
        return BehaviourTree(root)

    # Publish 
    def send_state_update(self, state_update : AgentUpdate):
        """ Send agent's runtime state to Mission Manager via ros topic """
        print("Publishing state update")
        # Create and fill ros message
        state_up_msg = AgentUpdateMsg()
        state_up_msg.agent_id = state_update.agent_id
        state_up_msg.runtime_state = state_update.runtime_state.to_json()

        # Publish message created
        self.state_update_publisher.publish(state_up_msg)
        print(f"Published state update: {state_up_msg}")
    
    def send_task_outcome(self, outcome_update : OutcomeUpdate):
        """ Send task outcome to Mission Manager via ros topic """
        print("Publishing outcome")
        # Create and fill ros message
        outcome_up_msg = OutcomeUpdateMsg()
        outcome_up_msg.task_id = outcome_update.task_id
        outcome_up_msg.agent_id = outcome_update.agent_id
        outcome_up_msg.outcome = outcome_update.outcome.value

        # Publish message created
        self.outcome_update_publisher.publish(outcome_up_msg)
        print(f"Published task outcome update: {outcome_up_msg}")

    # Subcribe
    def receive_assigments(self, agent_assignments_msg : AgentAssignmentMsg):
        """ Receive Agent assigments from High Planner via ros topic  """
        # Create and fill data structure from ros message data
        agent_assignments = AgentAssignments(agent_id=agent_assignments_msg.agent_id)
        assignments =  [TaskAssignment.from_json(assignment) for assignment 
                        in agent_assignments_msg.assignment_queue]
        agent_assignments.assignment_queue = assignments

        # Process structure internally
        self.process_agent_assignments(agent_assignments)

    def destroy_node(self):
        """ Cleanly shut down the Agent Plan Handler and its Behaviour Tree. """
        # Stop the BehaviourTree
        self.BT.shutdown()

        # Destroy the ROS node
        Node.destroy_node()

def run_agent_plan_handler_node(args=None):
    """Initialize and run an Agent Plan Handler ROS2 node."""
    # Parce argumentes between ros and python arguments:
    parser = ArgumentParser()

    parser.add_argument('--agent_description', type=str, default=None)
    parser.add_argument('--agent_id', type=int, default=None)

    python_args, ros_args = parser.parse_known_args(args)
    print(f"ros arg: {ros_args}, python arg: {python_args}")

    # Ros init
    rclpy.init(args=ros_args)

    # Node instance
    node = AgentPlanHandlerNode(python_args.agent_description,
                                python_args.agent_id)

    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
# IMPORTS
# standard libraries 
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
from argparse import ArgumentParser
from rosidl_runtime_py.convert import message_to_ordereddict

# internal modules
from high_planner.high_planner_class import HighPlanner
from core.mission_base import MissionProperties
from core.agent_base import AgentInstance
from core.task_base import TaskInstance
from core.communication_base import HighPlannerCall, AgentAssignments
from interfaces.msg import (HighPlannerCall as HighPlannerCallMsg,
                            AgentAssignment as AgentAssignmentMsg,
                            AssignmentPlan as AssignmentPlanMsg)

class HighPlannerNode(HighPlanner, Node):
    def __init__(self, HP_config_file):
        
        Node.__init__(self, "high_planner")

        get_ros_logger = rclpy.logging.get_logger

        HighPlanner.__init__(self, HP_config_file, get_logger=get_ros_logger)
        # Configure communications
        qos_call = QoSProfile(depth=1,
                        reliability=ReliabilityPolicy.RELIABLE,
                        durability=DurabilityPolicy.TRANSIENT_LOCAL)

        qos_plan = QoSProfile(depth=5,
                    reliability=ReliabilityPolicy.RELIABLE,
                    durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.assignment_publisher = self.create_publisher( 
            msg_type=AssignmentPlanMsg,
            topic="agent_assignments",
            qos_profile=qos_plan)

        self.HP_call_subcription = self.create_subscription(
            msg_type=HighPlannerCallMsg, 
            topic='high_planner_call', 
            callback=self.receive_high_planner_call,
            qos_profile=qos_call)

    # Subcribe
    def receive_high_planner_call(self, call_msg : HighPlannerCallMsg):
        """ Receive a request to replan from Mission Manager via ros topic """
        self.logger.info("Planner call received")
        self.HP_adapter.logger.debug(f"Info received : {call_msg}")

        # Transform ros message into usable dictionary:
        call = HighPlannerCall(
            mission_propieties=MissionProperties.from_json(call_msg.mission_propieties),
            task_list=[TaskInstance.from_json(task) for task in call_msg.task_list],
            agent_list=[AgentInstance.from_json(agent) for agent in call_msg.agent_list],
        )

        # Process call information and start planning
        self.process_high_planner_call(call)

    # Publish 
    def send_assigments(self, assigment_list : list[AgentAssignments], plan_id: int):
        """ Send tasks assigments to agents via ros topic.
        There is a common topic but a separate message for each agent. """
        plan_msg = AssignmentPlanMsg()
        plan_msg.plan_id = plan_id

        agent_msgs = []
        # Process and publish a message for agent
        for agent_assignment in assigment_list:
            # Create and fill new message, serializing only when necessary.
            agent_msg = AgentAssignmentMsg()
            agent_msg.agent_id = agent_assignment.agent_id
            agent_msg.assignment_queue = [t.to_json() for t in agent_assignment.assignment_queue]
            agent_msgs.append(agent_msg)

        plan_msg.plan = agent_msgs

        # Publish plan message with all assignments
        self.logger.info(f"Sending plan {plan_id}: {plan_msg}")
        self.assignment_publisher.publish(plan_msg)

def run_high_planner_node(args=None):
    """Initialize and run the High Planner ROS2 node."""
    # Parce argumentes between ros and python arguments:
    parser = ArgumentParser()

    parser.add_argument('--HP_config', type=str, default=None)

    python_args, ros_args = parser.parse_known_args(args)
    print(f"ros arg: {ros_args}, python arg: {python_args}")

    rclpy.init(args=ros_args)

    node = HighPlannerNode(HP_config_file=python_args.HP_config)

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        print("Interrupted, shutting down...")
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
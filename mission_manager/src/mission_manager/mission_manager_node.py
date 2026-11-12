"""  """
# IMPORTS
# standard libraries 
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
from rosidl_runtime_py.convert import message_to_ordereddict
from argparse import ArgumentParser
from std_msgs.msg import String

# internal modules
from mission_manager.mission_manager_class import MissionManager
from core.agent_base import AgentRuntimeState
from core.communication_base import (HighPlannerCall, AgentUpdate, OutcomeUpdate,
                                      AgentAssignments, TaskAssignment  )   # Internal data structures
from interfaces.msg import (                    # Custom ROS messages
    HighPlannerCall as HighPlannerCallMsg,
    AgentUpdate as AgentUpdateMsg, 
    OutcomeUpdate as OutcomeUpdateMsg,
    AgentAssignment as AgentAssignmentMsg,
    AssignmentPlan as AssignmentPlanMsg)

class MissionManagerNode(MissionManager,Node):
    """ ROS2 interface for Mission Manager """

    def __init__(self, initial_sceneario_path : str = None,
                 MM_config : str = "MM_default.yaml"):
        Node.__init__(self, "mission_manager")
        
        self.logger = rclpy.logging.get_logger("Mission Manager")
        MissionManager.__init__(self, initial_sceneario_path, MM_config, logger=self.logger)

        # Mission Manager publish in High Planner Call topic
        qos_call = QoSProfile(depth=1,
                        reliability=ReliabilityPolicy.RELIABLE,
                        durability=DurabilityPolicy.TRANSIENT_LOCAL)

        qos_plan = QoSProfile(depth=5,
                    reliability=ReliabilityPolicy.RELIABLE,
                    durability=DurabilityPolicy.TRANSIENT_LOCAL)

        qos_updates = QoSProfile(depth=100,
                    reliability=ReliabilityPolicy.RELIABLE,
                    durability=DurabilityPolicy.TRANSIENT_LOCAL)

        self.MM_publisher = self.create_publisher(
            msg_type=HighPlannerCallMsg, 
            topic='high_planner_call', 
            qos_profile=qos_call)

        # Subcription to agent update topic
        self.agent_update_subscription = self.create_subscription(
            msg_type=AgentUpdateMsg,
            topic="agents_state_update",
            callback=self.receive_agent_update,
            qos_profile=qos_updates)

        # Subcription to outcome update topic
        self.outcome_update_subscription = self.create_subscription(
            msg_type=OutcomeUpdateMsg,
            topic="task_outcome_update",
            callback=self.receive_outcome_update,
            qos_profile=qos_updates)

        # Subcription to task creation/modification requests topic
        self.agent_assigment_subscription = self.create_subscription(
            msg_type=AssignmentPlanMsg,
            topic="agent_assignments",
            callback=self.receive_assignment_plan,
            qos_profile=qos_plan)

        # Subcription to task creation/modification requests topic
        # TODO Task requests        
        self.task_request_subscription = self.create_subscription(
            msg_type=String,
            topic="task_request_topic",
            callback=self.receive_task_request,
            qos_profile=10)


    # Publish 
    def call_high_planner(self):
        """ Send comunication to high planner via ros topic """

        call_msg = HighPlannerCallMsg()
        call_msg.mission_propieties = self.mission_properties.to_json()
        call_msg.task_list = [task.to_json() for task in self._tasks_list.values()]
        call_msg.agent_list = [agent.to_json() for agent in self._agents_list.values()]

        # Pubish in High Planner call topic
        self.logger.info("Calling High Planner")
        self.MM_publisher.publish(call_msg)

    # Subcribe
    def receive_agent_update(self, update_msg : AgentUpdateMsg):
        """ Receive comunication from agent via ros topic """
        self.logger.info(f"Received agent {update_msg.agent_id} update")

        update = AgentUpdate(agent_id=update_msg.agent_id, 
                             runtime_state=AgentRuntimeState.from_json(update_msg.runtime_state))
        self.process_agent_update(update)

    def receive_outcome_update(self, outcome_msg : OutcomeUpdateMsg):
        """ Receive task creation / modification request via ros topic """
        self.logger.info(f"Received outcome {outcome_msg.outcome} for task {outcome_msg.task_id} from agent {outcome_msg.agent_id}")
        update_dict = dict(message_to_ordereddict(outcome_msg))
        outcome_update = OutcomeUpdate.from_dict(update_dict)
        self.process_outcome_update(outcome_update)

    def receive_task_request(self, request_msg):
        """ Receive task creation / modification request via ros topic """
        self.logger.info("Received task request")
        pass

    def receive_assignment_plan(self, plan_msg: AssignmentPlanMsg):
        """ Receive the full plan from High Planner and deserialize all entries. """
        self.logger.debug(f"Received plan {plan_msg.plan_id} with {len(plan_msg.plan)} assignments")

        plan = []
        for agent_msg in plan_msg.plan:
            agent_assignments = AgentAssignments(agent_id=agent_msg.agent_id)
            agent_assignments.assignment_queue = [
                TaskAssignment.from_json(a) for a in agent_msg.assignment_queue
            ]
            plan.append(agent_assignments)

        # Process structure internally (no ROS dependency)
        self.process_assignment_plan(plan_msg.plan_id, plan)

    def shut_down_system(self):
        self.logger.info("Closing down...")
        rclpy.shutdown()                  

def run_mission_manager_node(args=None):
    """Initialize and run the Mission Manager ROS2 node."""
    # Parce argumentes between ros and python arguments:
    parser = ArgumentParser()

    parser.add_argument('--initial_scenario', type=str, default=None)
    parser.add_argument('--MM_config', type=str, default=None)

    python_args, ros_args = parser.parse_known_args(args)
    print(f"ros arg: {ros_args}, python arg: {python_args}")

    rclpy.init(args=ros_args)

    node = MissionManagerNode(python_args.initial_scenario,
                              python_args.MM_config)

    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
# IMPORTS
# standard libraries 
from rclpy.node import Node
from std_msgs.msg import String

# internal modules
from high_planner.high_planner_class import HighPlanner
from core.communication_base import HighPlannerCall, AgentAssignment
from interfaces.msg import HighPlannerCall as HighPlannerCallMsg
                            


class HighPlannerNode(HighPlanner, Node):
    def __init__(self, HP_config_file):
        HighPlanner.__init__(self, HP_config_file)
        Node.__init__(self, "high_planner")

        # Configure communications
        self.assigment_publisher = self.create_publisher( 
            msg_type=String,
            topic="task_assigment_topic",
            qos_profile=15)

        self.HP_call_subcription = self.create_subscription(
            msg_type=HighPlannerCallMsg, 
            topic='high_planner_call_topic', 
            callback=self.receive_high_planner_call,
            qos_profile=3)

    # Subcribe
    def receive_high_planner_call(self, call_msg : HighPlannerCallMsg):
        """ Receive a request to replan from Mission Manager via ros topic """
        self.HP_adapter.logger.info("Planner call received, starting planning")
        self.HP_adapter.logger.debug(f"Info received : {call_msg}")

        # Transform ros message into usable dictionary:

        call = HighPlannerCall.from_json(call_msg)

        # Process call information and start planning
        self.process_high_planner_call(call)

    # Publish 
    def send_assigments(self, assigments : list[AgentAssignment]):
        """ Send task assigment to agent via ros topic """
        # TODO
        #assigment_msg = AgentAssignmentMsg()
        #self.logger.debug(f"Sending this assigment {assigment_msg}")
        #self.assigment_publisher.publish(assigment_msg)
        pass
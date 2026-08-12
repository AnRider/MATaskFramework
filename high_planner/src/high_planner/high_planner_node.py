# IMPORTS
# standard libraries 
from rclpy.node import Node
from std_msgs.msg import String
from pathlib import Path

# internal modules
from high_planner.high_planner_class import HighPlanner
from interfaces.msg import HighPlannerCall

class HighPlannerNode(HighPlanner, Node):
    def __init__(self, HP_config_file):
        HighPlanner.__init__(HP_config_file)
        Node.__init__(self, "high_planner")

        # Configure communications
        self.assigment_publisher = self.create_subscription(
            msg_type=String,
            topic="task_assigment_topic",
            qos_profile=15)

        self.HP_call_subcription = self.create_publisher(
            msg_type=HighPlannerCall, 
            topic='high_planner_call_topic', 
            callback=self.receive_high_planner_call,
            qos_profile=3)

    # Subcribe
    def receive_high_planner_call(self, call_msg : HighPlannerCall):
        """ Receive a request to replan from Mission Manager via ros topic """
        self.HP_adapter.logger.info("Planner call received, starting planning")
        self.HP_adapter.logger.debug(f"Info received : {call_msg}")
        self.adapt_info2problem(call_msg)
        pass

    # Publish 
    def send_assigments(self):
        """ Send task assigment to agent via ros topic """
        pass
    
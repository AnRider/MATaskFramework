# IMPORTS
# standard libraries 
from rclpy.node import Node
from std_msgs.msg import String

# internal modules
from high_planner.high_planner_adapter import HighPlannerAdapter
from high_planner.high_planner_solver import HighPlannerSolver
from interfaces.msg import HighPlannerCall


class HighPlannerNode(Node):
    def __init__(self):
        Node.__init__(self, "high_planner")

        # Instanciate adapter and solver
        # TODO
        self.HP_adapter : HighPlannerAdapter 
        self.HP_solver : HighPlannerSolver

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
    def publish_assigment(self):
        """ Send task assigment to agent via ros topic """
        pass
    
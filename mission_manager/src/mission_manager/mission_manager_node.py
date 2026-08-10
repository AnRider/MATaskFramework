# IMPORTS
# standard libraries 
import rclpy
from rclpy.node import Node

from std_msgs.msg import String

# internal modules
from mission_manager_class import MissionManager
from interfaces.msg import HighPlannerCall, AgentUpdate, OutcomeUpdate

class MissionManagerNode(MissionManager,Node):
    def __init__(self):
        MissionManager.__init__(self)
        Node.__init__(self, "mission_manager")

        # Mission Manager publish in High Planner Call topic
        self.MM_publisher = self.create_publisher(
            msg_type=HighPlannerCall, 
            topic='HighPlannerCall', 
            qos_profile=3)

        # Subcription to agent update topic
        self.agent_update_subscription = self.create_subscription(
            msg_type=AgentUpdate,
            topic="topic",
            callback=self.receive_agent_update,
            qos_profile=10)

        # Subcription to outcome update topic
        self.outcome_update_subscription = self.create_subscription(
            msg_type=OutcomeUpdate,
            topic="topic",
            callback=self.receive_agent_update,
            qos_profile=10)

        # Subcription to task creation/modification requests topic
        # TODO Task requests        
        self.task_request_subscription = self.create_subscription(msg_type=String,topic="topic",callback=self.receive_task_request,qos_profile=10)


    # Publish 
    def call_high_planner(self):
        """ Send comunication to high planner via ros topic """
        print("Calling High Planner")
        print(f"Mission propieties {self.mission_properties.__str__}")
        print(f"Task list {self.__tasks_list.__str__}")
        print(f"Task 1 {self.__tasks_list[1].__str__}")


        pass

    # Subcribe
    def receive_agent_update(self):
        """ Receive comunication from agent via ros topic """
        print("Received agent update")
        pass

    def receive_task_request(self):
        """ Receive task creation / modification request via ros topic """
        print("Received task request")
        pass

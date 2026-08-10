import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class TestNode(Node):

    def __init__(self):
        super().__init__("test_node")

        self.sub = self.create_subscription(
            String,
            "/test",
            self.callback,
            10
        )

    def callback(self, msg):
        print(msg.data)

rclpy.init()
node = TestNode()
print('Subcription funcional')
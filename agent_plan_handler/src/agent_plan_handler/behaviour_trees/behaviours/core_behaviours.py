import py_trees
from py_trees.common import Status

from core.agent_base import AgentStatus
from core.task_base import TaskAssigment, TaskOutcome
from agent_plan_handler.agent_plan_handler_base import AgentPlanHandler

class WaitAssigment(py_trees.behaviour.Behaviour):

    def __init__(self,agent_plan_handler):
        super().__init__("SentOutcome")
        self.aph : AgentPlanHandler = agent_plan_handler

    def update(self):
        #if self.aph.agent_instance.agent_runtime_state.agent_status is AgentStatus.IDLE:
        if len(self.aph.task_assigment_queue) != 0:
            return Status.SUCCESS

        print("Waiting assigment")
            
        return Status.RUNNING

class AskAssigment(py_trees.behaviour.Behaviour):

    def __init__(self,agent_plan_handler):
        super().__init__("AskAssigment")
        self.aph : AgentPlanHandler = agent_plan_handler

    def update(self):
        # TODO: Check task conditions / agent condition
        
        return Status.SUCCESS


class AcceptAssigment(py_trees.behaviour.Behaviour):

    def __init__(self,agent_plan_handler):
        super().__init__("AcceptAssigment")
        self.aph : AgentPlanHandler = agent_plan_handler

    def update(self):
        print("Task accepted")

        if len(self.aph.task_assigment_queue) != 0:
            task_assigned : TaskAssigment = self.aph.task_assigment_queue.pop(0)
        else:
            return Status.FAILURE

        self.aph.current_task_assigned = task_assigned

        # Update agent state info
        self.aph.agent_instance.update_agent_status(AgentStatus.EXECUTING)

        agent_state = self.aph.agent_instance.agent_runtime_state

        agent_state.current_task = task_assigned.task_id
        agent_state.current_role = task_assigned.task_role
    
        return Status.SUCCESS


class RejectAssigment(py_trees.behaviour.Behaviour):

    def __init__(self,agent_plan_handler):
        super().__init__("RejectAssigment")
        self.aph : AgentPlanHandler = agent_plan_handler

    def update(self):
        print("Task rejected")
        return Status.FAILURE

class SentOutcome(py_trees.behaviour.Behaviour):

    def __init__(self,agent_plan_handler):
        name = "SentOutcome"
        super().__init__(name)
        self.aph : AgentPlanHandler = agent_plan_handler

        self.blackboard = self.attach_blackboard_client(name=name)

        self.blackboard.register_key(
            key="try_result",
            access=py_trees.common.Access.READ
        )
        

    def update(self):
        print("Sending Outcome to Mission Manager")
        outcome : TaskOutcome | None = None

        # Read excecution result from blackboard
        tree_result : Status = self.blackboard.try_result   # Tree result

        # Transform tree status to task outcome
        if tree_result is Status.SUCCESS:
            outcome = TaskOutcome.SUCCESS
        elif tree_result is Status.FAILURE:
            outcome = TaskOutcome.FAILRE

        print(f"Tree result: {tree_result}, task outcome : {outcome}")

        # Process (and send) outcome
        self.aph.process_task_outcome(outcome)

        # Continue tree 
        print("Continuing tree")
        return Status.SUCCESS
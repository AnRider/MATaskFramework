import py_trees

from core.agent_base import AgentInstance, AgentStatus
from core.task_base import TaskAssigment

class AskAssigment(py_trees.behaviour.Behaviour):

    def __init__(self,agent,task):
        super().__init__("AskAssigment")
        self.agent = agent
        self.task = task

    def update(self):
        # TODO: Check task conditions / agent condition
        
        return py_trees.common.Status.SUCCESS


class AcceptAssigment(py_trees.behaviour.Behaviour):

    def __init__(self,agent,task):
        super().__init__("AcceptAssigment")
        self.agent : AgentInstance = agent
        self.task : TaskAssigment = task

    def update(self):
        print("Task accepted")

        self.agent.update_agent_status(AgentStatus.EXECUTING)
        self.agent.agent_runtime_state.current_task = self.task.task_id
        self.agent.agent_runtime_state.current_role = self.task.task_role
    
        return py_trees.common.Status.SUCCESS


class RejectAssigment(py_trees.behaviour.Behaviour):

    def __init__(self,agent,task):
        super().__init__("RejectAssigment")
        self.agent = agent
        self.task = task

    def update(self):
        print("Task rejected")
        return py_trees.common.Status.FAILURE

class SentOutcome(py_trees.behaviour.Behaviour):

    def __init__(self,agent,task):
        super().__init__("SentOutcome")
        self.agent = agent
        self.task = task

    def update(self):
        print("Sending Outcome to Mission Manager")
        return py_trees.common.Status.SUCCESS
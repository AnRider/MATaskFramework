from rich import print
from core.agent_base import AgentDescription
from core.agent_update_base import OutcomeUpdate
from core.task_base import TaskAssigment, AgentRequirement, TaskOutcome
from agent_plan_handler.agent_plan_handler_base import AgentPlanHandler,TaskDescription

# Agent PH instance:
a_description = AgentDescription(role_capacities = ["base"])

agent = AgentPlanHandler(description=a_description, agent_id = 1)
print(agent)

# Assign a task to agent
task_descr = TaskDescription("basic_task", agent_requirements = AgentRequirement(role="base"))
assigment = [ TaskAssigment(task_id=2,task_role="base",task_description= task_descr) ]
print(assigment)

agent.process_task_assigment(assigment)

print(agent)

# Process task outcome:
Outcome_up = OutcomeUpdate(2,TaskOutcome.SUCCESS)
agent.sent_update(outcome_update = Outcome_up)
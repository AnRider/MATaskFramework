from rich import print
from core.agent_base import AgentDescription
from core.communication_base import OutcomeUpdate, AgentAssignments, TaskAssignment
from core.task_base import AgentRequirement, TaskOutcome, TaskDescription
from agent_plan_handler.agent_plan_handler_class import AgentPlanHandler

# Agent PH instance:
a_description = AgentDescription(role_capacities = ["base"])

agent = AgentPlanHandler(description=a_description, agent_id = 1)
print(agent)

# Assign a task to agent
task_descr = TaskDescription("basic_task", agent_requirements = AgentRequirement(role="base"))
assigment = [ TaskAssignment(task_id=2,task_role="base",task_description= task_descr) ]
print(assigment)

agent_assignments = AgentAssignments(agent.agent_instance.agent_id, [assigment])

agent.process_agent_assignments(agent_assignments)

print(agent)

# Create Update for sending:
up = agent.create_state_update()
print(f"State update: {up}")

# Process task outcome:
outcome = TaskOutcome.SUCCESS
agent.finnish_task(outcome)       
outcome_update = agent.create_outcome_update(2,outcome)
print(f"Outcome update: {outcome_update}")
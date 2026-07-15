# IMPORTS
# standard libraries 
from rich import print
from rich.tree import Tree

# internal modules
from core.agent_base import *
from core.task_base import *
from core.agent_update_base import *
from mission_manager.mission_manager_class import *


# create agent instance
agent_description = AgentDescription()
agent_description.add_agent_capacity('transportador')
#print(agent_description)

agent = AgentInstance(1, agent_description)
#print(agent)


# create task instance
task_description = TaskDescription()
task_description.add_agent_requirement('transportador')
#print(description)

task_properties = TaskProperties(deadline_time = 10)
#print(properties)

task = TaskInstance(1, task_description, task_properties)
#print(task)

# Instance Mission Manager
MM = MissionManager()

# Add task and Agent to Mission Manager
print("Add task and Agent to Mission Manager")
MM.create_task(task_description, task_properties)
MM.add_agent(agent)


# Assigning task and update state
print("Assigning task and update state")
agent.update_assigned_task(task_id = 1)
agent_update = AgentUpdate(agent)
print(agent)
print(MM)
MM.process_agent_update(agent_update = agent_update)
print(agent)
print(MM)

# Finish task and update the outcome
print("Finish task and update the outcome")
agent.update_agent_status(AgentStatus.IDLE)
agent_update = AgentUpdate(agent, outcome_update=OutcomeUpdate(1,TaskOutcome.SUCCESS))
MM.process_agent_update(agent_update = agent_update)
MM.print_agents()
MM.print_tasks()

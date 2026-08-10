# IMPORTS
# standard libraries 
from rich import print
from rich.tree import Tree

# internal modules
from core.agent_base import *
from core.task_base import *
from core.agent_update_base import *
from .mission_manager_class import *
from mission_manager.mission_manager_class import *
from mission_manager.mission_manager_node import *
from mission_manager.mission_data_base import *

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
MM = MissionManagerNode()

# 
print("Add event to MM plannign policy")
idle_event = PlanningEvent(to_agent_status_list=[AgentStatus.IDLE],
                           from_agent_status_list=list(AgentStatus),
                           event_name="idle_agent")

MM._planning_policy.add_planning_event(idle_event)
print(MM._planning_policy)

# Add task and Agent to Mission Manager
print("Add task and Agent to Mission Manager")
MM.create_task(task_description, task_properties)
MM.add_agent(agent)


# Assigning task and update state
print("Assigning task and update state")
agent.update_assigned_task(task_id = 1)
agent_update = AgentUpdate(agent_id=agent.agent_id, runtime_state=agent.agent_runtime_state)
print(agent)
print(MM)
MM.process_agent_update(agent_update = agent_update)
print(agent)
print(MM)

# Finish task and update the outcome
print("Finish task and update the outcome")
print("Updating outcome")
outcome = OutcomeUpdate(agent.agent_runtime_state.current_task, agent.agent_id,
                        TaskOutcome.SUCCESS)
MM.process_outcome_update(outcome)
agent.update_agent_status(AgentStatus.IDLE)
agent_update = AgentUpdate(agent_id=agent.agent_id, runtime_state=agent.agent_runtime_state)
MM.process_agent_update(agent_update = agent_update)
MM.print_agents()
MM.print_tasks()

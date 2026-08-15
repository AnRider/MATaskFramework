# IMPORTS
# standard libraries 

from rich import print

# internal modules
from high_planner.high_planner_class import HighPlanner
from mission_manager.mission_data_base import MissionProperties
from core.task_base import *

HP = HighPlanner("HP_default.yaml")

# create task instance
task_description = TaskDescription()
task_description.add_agent_requirement('transportador')
task_properties = TaskProperties(deadline_time = 10)
task = TaskInstance(1, task_description, task_properties)
print(f"Task initial {task}")
task_json = task.to_json()
print(f"Task converted {task_json}")
task_recovered = TaskInstance.from_json(task_json)
print(f"Task recoved {task_recovered}")
print(f"Same? {task_recovered == task}")

call_dict = {'mission_propieties': '{"mission_deadline": null}',
             'task_list': [ '{"task_id": 1, "task_description": {"model_name": "", "agent_requirements": [{"role": "transportador", "quantity": 1}]}, "task_properties": {"deadline_time": 10, "initial_time": 0.0, "max_tries": 3}, "task_runtime_state": {"task_status": "FINISHED", "outcomes": ["SUCCESS"], "current_try": 1, "agent_assigned": []}}',
             '{"task_id": 2, "task_description": {"model_name": "", "agent_requirements": [{"role": "transportador", "quantity": 1}]}, "task_properties": {"deadline_time": 10, "initial_time": 0.0, "max_tries": 3}, "task_runtime_state": {"task_status": "FINISHED", "outcomes": ["SUCCESS"], "current_try": 1, "agent_assigned": []}}',
             '{"task_id": 3, "task_description": {"model_name": "", "agent_requirements": [{"role": "transportador", "quantity": 1}]}, "task_properties": {"deadline_time": 10, "initial_time": 0.0, "max_tries": 3}, "task_runtime_state": {"task_status": "FINISHED", "outcomes": ["SUCCESS"], "current_try": 1, "agent_assigned": []}}'],
             'agent_list': ['{"agent_id": 1, "agent_description": {"model_name": "", "role_capacities": ["transportador"]}, "agent_runtime_state": {"agent_status": "IDLE", "current_task": null, "current_role": null}}']
            }

HP.process_high_planner_call(call_dict)
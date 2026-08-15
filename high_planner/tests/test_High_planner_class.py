# IMPORTS
# standard libraries 

from rich import print

# internal modules
from high_planner.high_planner_class import HighPlanner

HP = HighPlanner("HP_default.yaml")

call_dict = {'mission_propieties': '{"mission_deadline": null}',
             'task_list': [ '{"task_id": 1, "task_description": {"model_name": "", "agent_requirements": [{"role": "transportador", "quantity": 1}]}, "task_properties": {"deadline_time": 10, "initial_time": 0.0, "max_tries": 3}, "task_runtime_state": {"task_status": "FINISHED", "outcomes": ["SUCCESS"], "current_try": 1, "agent_assigned": []}}',
             '{"task_id": 2, "task_description": {"model_name": "", "agent_requirements": [{"role": "transportador", "quantity": 1}]}, "task_properties": {"deadline_time": 10, "initial_time": 0.0, "max_tries": 3}, "task_runtime_state": {"task_status": "FINISHED", "outcomes": ["SUCCESS"], "current_try": 1, "agent_assigned": []}}',
             '{"task_id": 3, "task_description": {"model_name": "", "agent_requirements": [{"role": "transportador", "quantity": 1}]}, "task_properties": {"deadline_time": 10, "initial_time": 0.0, "max_tries": 3}, "task_runtime_state": {"task_status": "FINISHED", "outcomes": ["SUCCESS"], "current_try": 1, "agent_assigned": []}}'],
             'agent_list': ['{"agent_id": 1, "agent_description": {"model_name": "", "role_capacities": ["transportador"]}, "agent_runtime_state": {"agent_status": "IDLE", "current_task": null, "current_role": null}}']
            }

HP.process_high_planner_call(call_dict)
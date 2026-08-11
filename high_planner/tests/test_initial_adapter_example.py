from high_planner.high_planner_adapter  import *
from high_planner.high_planner_data_base import *
from high_planner.example_solver.mrta_solver_example import *

# HP adapter instance
HP_adapter = HighPlannerAdapter(cfg_file="simple_ubication_adapter_cfg.json", cfg_dir="example_solver")

# Example received info for adapting info test
task_list = []
agent_list = []

adapter_info = {
    "tasks_list" : task_list,
    "agents_list" : agent_list
}

solver_input = HP_adapter.adapt_info2problem(adapter_info)

# HP solver instance
HP_solver = distance_mrta_solver()
print("HP solver instanced")

HP_solver.solve_task_allocation(**solver_input)
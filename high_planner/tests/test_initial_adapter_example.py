# IMPORTS
# external libraries
from pathlib import Path
import yaml
from rich import print

from high_planner.high_planner_adapter  import *
from high_planner.high_planner_data_base import *
from high_planner.solvers.greedy_distance_mrta import greedy_distance_mrta

# Resolve paths
ROOT_DIR = LOG_DIR = Path(__file__).resolve().parent.parent.parent
CFG_PATH = ROOT_DIR / "high_planner" / "config" / "adapter_config"
SCENARIOS_PATH = ROOT_DIR / "scenarios" / "src"

print(ROOT_DIR)


# HP adapter instance w configuration
HP_adapter = HighPlannerAdapter(cfg_file="compatibility_location_cfg.json",
                                cfg_dir=CFG_PATH)

# Example received info for adapting info test
task_list = []
agent_list = []

# Using scenerio
scenario_file = SCENARIOS_PATH / "scenario_basic_sim_2_5.yaml"

if scenario_file:
    with open(scenario_file, "r") as f:
        scenario_dict = yaml.safe_load(f)

    tasks_list = [TaskInstance.from_dict(task) 
                        for task in scenario_dict["tasks_list"]]
    agents_list = [AgentInstance.from_dict(task) 
                        for task in scenario_dict["agents_list"]]


adapter_info = {
    "task_list" : tasks_list,
    "agent_list" : agents_list
}

solver_input = HP_adapter.adapt_info2problem(adapter_info)

# HP solver instance
HP_solver = greedy_distance_mrta()
print("HP solver instanced")

HP_solver.solve_task_allocation(**solver_input)
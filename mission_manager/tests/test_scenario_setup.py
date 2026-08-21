# IMPORTS
# standard libraries 
from pathlib import Path
import yaml
from rich import print

# internal modules
from mission_manager.mission_manager_class import MissionManager

# Resolve path
ROOT_DIR = LOG_DIR = Path(__file__).resolve().parent.parent.parent
SCENARIOS_PATH = ROOT_DIR / "scenarios" / "src"
print(ROOT_DIR)
scenario_file = SCENARIOS_PATH / "scenario_basic_sim_2_5.yaml"

# Check correct path
with open(scenario_file, "r") as f:
    scenario_dict = yaml.safe_load(f)
    print(scenario_dict)

# Instance Mission Manager
MM = MissionManager(scenario_file)
print(MM._tasks_list)
print(MM._agents_list)
print(MM.mission_properties)
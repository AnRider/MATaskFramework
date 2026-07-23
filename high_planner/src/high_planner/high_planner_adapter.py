# IMPORTS
# external libraries
from pathlib import Path
import json

# internal modules
from core.task_base import TaskInstance, TaskAssigment
from core.agent_base import AgentInstance
from high_planner.high_planner_data_base import SolverProblem, SolverSolution, PlannerAdapterConfig



class HighPlannerAdapter():
    """
    High Planner Adapter

    The main function of this module is to adapt information between mission state and description, both tasks and agents,
    and the High Planner Solver input and output data.
    """

    def __init__(self, planner_adapter_cfg : PlannerAdapterConfig | None = None, file_name : str = "" ,file_dir : str = ""):
        if planner_adapter_cfg is not None:
            self.adapter_cfg : PlannerAdapterConfig = planner_adapter_cfg 
        else:
            self.import_adapter_cfg_json(file_name, file_dir)

    def import_adapter_cfg_json(self, file_name : str ,file_dir : str = ""):
        """_summary_

        Args:
            file_name (str): Adapter configuration file name with ".json" ending
            file_dir (str, optional): Optional folder direction of file from this class definition path. Defaults to "".
        """
        config_path = Path(__file__).parent / file_dir / file_name

        with open(config_path, "r", encoding="utf-8") as f:
            self.adapter_cfg = json.load(f)

        print(self.adapter_cfg)

    def adapt_info2problem(task_list : list[TaskInstance], agents_list : list[AgentInstance]):
        """ """
        problem : SolverProblem

        return problem
    
    def adapt_solution2assigment(solution : SolverSolution):
        """ """
        assigments: list[TaskAssigment]


        return assigments

    def change_planner(self, new_planner_adapter_cfg : PlannerAdapterConfig):
        self.adapter_cfg = new_planner_adapter_cfg
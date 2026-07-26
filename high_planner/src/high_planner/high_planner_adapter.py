# IMPORTS
# external libraries
from pathlib import Path
import json
from rich import print

# internal modules
from core.task_base import TaskInstance, TaskAssigment
from core.agent_base import AgentInstance
from high_planner.high_planner_data_base import *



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
        """ Open json file with configuration and save as correspondent clases

        Args:
            file_name (str): Adapter configuration file name with ".json" ending
            file_dir (str, optional): Optional folder direction of file from this class definition path. Defaults to "".
        """
        # Create file path
        config_path = Path(__file__).parent / file_dir / file_name
        print(config_path)

        # Open json file
        with open(config_path, "r", encoding="utf-8") as f:
            cfg_dict = json.load(f)

        # Transforn into parameter mapping class:
        solver_input = [ParameterMapping(**m) for m in cfg_dict["solver_input"]]
        solver_output= [ParameterMapping(**m) for m in cfg_dict["solver_output"]]

        # Save as PlannerAdapterConfig class            
        self.adapter_cfg =  PlannerAdapterConfig(
            solver_input=solver_input,
            solver_output=solver_output
        )

        print(self.adapter_cfg)

    def adapt_info2problem(self, adapter_info : dict):
        """ """
        problem = {}
        parameter_map : ParameterMapping

        # For each parameter resolve its value and add to problem dict or solver input parameters
        for parameter_map in self.adapter_cfg.solver_input:
            value = self.resolve_parameter_map(parameter_map, adapter_info)
            problem[parameter_map.target] = value
            print(f"problem = {problem}")

        print(problem)

        return problem
    
    def adapt_solution2assigment(solution : SolverSolution):
        """ """
        assigments: list[TaskAssigment]


        return assigments

    def change_planner(self, new_planner_adapter_cfg : PlannerAdapterConfig):
        self.adapter_cfg = new_planner_adapter_cfg

    def resolve_parameter_map(self, mapping : ParameterMapping, adapter_info : dict):
        print(mapping)
        if mapping.value is not None:
            return mapping.value
        else:
            # Resolver de json strings a funcion y valor
            source_values = [adapter_info[source] for source in mapping.source]
            method = getattr(self, mapping.adapter_method)
            #print(source_values)
            #print(method)

            value = method(*source_values)

            return value

    """ 
    ---------------------------------------------------
    Method functions for diferent parameter adaptations
    ---------------------------------------------------- 
    """
    def _specify_problem_dimensions(self, tasks_list, agents_list):
        print("_specify_problem_dimensions")
        return ""

    def _list_task_ubication(self, tasks_list):
        print("_list_task_ubication")
        return ""
    
    def _list_agent_ubication(self,agents_list):
        print("Compatibility matrix")
        return ""

    def _create_compatibility_matrix(self, tasks_list, agents_list):
        print("Compatibility matrix")
        return ""

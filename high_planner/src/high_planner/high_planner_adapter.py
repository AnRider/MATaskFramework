# IMPORTS
# external libraries
import json
import logging
from pathlib import Path
from datetime import datetime
from sys import stdout

# internal modules
from core.task_base import TaskInstance, TaskDescription
from core.agent_base import AgentInstance
from core.communication_base import AgentAssignment, Assignment, HighPlannerCall
from high_planner.high_planner_data_base import *

# Logger constant configuration
# .../src/high_planner/logs
LOG_DIR = Path(__file__).resolve().parent.parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
LOG_FILE = LOG_DIR / f"high_planner_adapter_{timestamp}.log"

class HighPlannerAdapter():
    """
    High Planner Adapter

    The main function of this module is to adapt information between mission state and description, both tasks and agents,
    and the High Planner Solver input and output data.
    """

    def __init__(self, planner_adapter_cfg : PlannerAdapterConfig | None = None, 
                 cfg_file : str = "" ,
                 cfg_dir : str = "",
                 logger = None,
                 log_file = None):
        
        # Logger configuration
        if not log_file:
            # If no external log direction is provided, use logs folder inside module
            log_file = LOG_FILE
        if logger is not None:
            # Use logger provided by the derived class (e.g. ROS logger)
            self.logger = logger
        else:
            # If no logger is provided, use Python's standard logging
            self.logger = logging.getLogger("High Planner Adapter")
            logging.basicConfig(
                level=logging.DEBUG,
                format="[%(levelname)s] %(asctime)s - %(name)s: %(message)s",
                handlers=[
                    logging.StreamHandler(stdout),
                    logging.FileHandler(log_file)
                ]
            )

        self.logger.debug("Creating High Planner Adapter instance")

        if planner_adapter_cfg is not None:
            self.adapter_cfg : PlannerAdapterConfig = planner_adapter_cfg 
        else:
            self.import_adapter_cfg_json(cfg_file, cfg_dir)

        self.logger.info("High Planner Adapter instanced")

    def import_adapter_cfg_json(self, file_name : str ,file_dir : str = ""):
        """ Open json file with configuration and save as correspondent clases

        Args:
            file_name (str): Adapter configuration file name with ".json" ending
            file_dir (str, optional): Optional folder direction of file from this class definition path. Defaults to "".
        """
        # Create file path
        config_path = Path(__file__).parent / file_dir / file_name
        self.logger.debug(f"Opening High Planner Adapter Congiguration file : {config_path}")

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

        self.logger.debug(f"Using the following configuration : {self.adapter_cfg}")

    def adapt_info2problem(self, adapter_info : dict):
        """ """
        self.logger.debug(f"Adapting info received")
        problem = {}
        parameter_map : ParameterMapping

        # For each parameter resolve its value and add to problem dict or solver input parameters
        for parameter_map in self.adapter_cfg.solver_input:
            value = self.resolve_parameter_map(parameter_map, adapter_info)
            problem[parameter_map.target] = value

        self.logger.debug(f"Call information adapted : {problem}")

        return problem
    
    def adapt_solution2assigment(self, solution, problem_data : HighPlannerCall):
        """ """
        self.logger.debug(f"Adapting solver output to assignments")
        parameter_map : ParameterMapping
        solution_dict = {}
        #self.logger.debug(f"Solution received : {solution}")
        # For each parameter resolve its value and add to problem dict or solver input parameters
        for parameter_map in self.adapter_cfg.solver_output:
            value = self.resolve_parameter_map(parameter_map, solution)
            solution_dict[parameter_map.target] = value

        # Add task description from problem data:
        assignment_list : list[AgentAssignment] = solution_dict["assignments"]
        for agent_assignemnt in assignment_list:
            for assignment in agent_assignemnt.assignment_queue:
                task_id = assignment.task_id
                description : TaskDescription = problem_data.task_list[task_id-1].task_description
                assignment.task_description = description

        #self.logger.debug(f"Solution adapted : {solution_dict}")

        return solution_dict

    def change_planner(self, new_planner_adapter_cfg : PlannerAdapterConfig):
        self.adapter_cfg = new_planner_adapter_cfg

    def resolve_parameter_map(self, mapping : ParameterMapping, adapter_info):
        """ Resolve a single parameter mapping using the provided adapter information.

        Args:
            mapping (ParameterMapping): Configuration defining the target parameter, 
                the source data to use, an optional adapter method, or a constant value. 
                Its parameters are:
                - target: Name of the target parameter.
                - source: Specification of source data used, can be None (use all adapter info),
                          string (key name or object's attribute), int (list index) or a list (str or int). 
                - adapter_method: Optional method used to transform the source value.
                - value: Optional constant value used instead of source data.
            adapter_info (list | dict | object): All posible source data. 

        Returns:
            value : The resolved value.
        """
        self.logger.debug(f"Resolving parameter mapping for {mapping.target}")

        # Constant value
        if mapping.value is not None:                                                           
            return mapping.value
        else:
            # Get source values
            if mapping.source is None:                                                          # Whole adapter info
                source_values = [adapter_info] 
            elif isinstance(mapping.source, (int,str)):                                         # Single element
                source_values = [self._get_source_value(mapping.source, adapter_info)]   
            elif isinstance(mapping.source, list):                                              # Several elements
                source_values = [self._get_source_value(source, adapter_info) for source in mapping.source]     

            # Optional adapter method
            if mapping.adapter_method is None:
                value = source_values
            else:
                method = getattr(self, mapping.adapter_method)
                value = method(*source_values)

            return value

    def _get_source_value(self, source, adapter_info):
        # Get source value of the element specified in source
        if isinstance(source, str):
            if isinstance(adapter_info,dict):                                               # Key name for dictionary
                source_value = [adapter_info[source]]    
            elif isinstance(adapter_info,object):                                           # Attribute name for object
                source_value = [getattr(adapter_info, source)] 
        elif isinstance(source, int):                                               # Element position in list
            source_value = [adapter_info[source]]

        return source_value
    
    """ 
    ---------------------------------------------------
    Method functions for diferent parameter adaptations
    ---------------------------------------------------- 
    """
    def _specify_problem_dimensions(self, tasks_list, agents_list):
        self.logger.debug("_specify_problem_dimensions")
        return ""

    def _list_task_ubication(self, tasks_list):
        self.logger.debug("_list_task_ubication")
        task_location_list = []
        for task in tasks_list:
            pass

        return ""
    
    def _list_agent_ubication(self,agents_list):
        self.logger.debug("Compatibility matrix")
        return ""

    def _create_compatibility_matrix(self, tasks_list, agents_list):
        self.logger.debug("Compatibility matrix")
        return ""

    def _agent_task_pairs_to_assignments(self, agent_task_pairs):
        # Basic assigment information as a dict{agent_id : list(task_id)}
        assignment_list = []
        for pair in agent_task_pairs:

            agent_id = pair[0]

            agent_assignment = AgentAssignment(agent_id = agent_id)

            tasks_assigned = pair[1:]
            for task_id in tasks_assigned:
                agent_assignment.assignment_queue.append(Assignment(task_id))

            assignment_list.append(agent_assignment)

        return assignment_list

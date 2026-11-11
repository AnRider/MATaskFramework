"""
High Planner module (HP)

The main function of this module is to plan and assign tasks to the agents in the system.
To achieve this, it includes a solver, which contains an algorith that generates the plan,
and an adapter, which translates the information received from the Mission Manager into 
the specific format required by the solver, as well as translating the resulting plan 
and task assignments back into the system's format.
"""

# IMPORTS
# standard libraries 
from pathlib import Path
import yaml
import importlib
import logging
from datetime import datetime
from sys import stdout
from time import perf_counter_ns

# internal modules
from core.communication_base import HighPlannerCall
from high_planner.high_planner_adapter import HighPlannerAdapter
from high_planner.high_planner_solver import HighPlannerSolver

# .../high_planner/config
HP_CONFIG_PATH =  Path(__file__).resolve().parent.parent.parent / "config"

# Logger constant configuration
# .../src/high_planner/logs
LOG_DIR = Path(__file__).resolve().parent.parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
LOG_FILE = LOG_DIR / f"high_planner_{timestamp}.log"

class HighPlanner():
    def __init__(self, HP_config_file : str,
                 get_logger = None,
                 log_file = None):
                         
        # Logger configuration
        if not log_file:
            # If no external log direction is provided, use logs folder inside module
            log_file = LOG_FILE
        if get_logger is not None:
            # Use logger provided by the derived class (e.g. ROS logger)
            self.logger = get_logger("high_planner")
        else:
            # If no logger is provided, use Python's standard logging
            self.logger = logging.getLogger("high_planner")
            logging.basicConfig(
                level=logging.DEBUG,
                format="[%(levelname)s] %(asctime)s - %(name)s: %(message)s",
                handlers=[
                    logging.StreamHandler(stdout),
                    logging.FileHandler(log_file)
                ]
            )

        self.logger.debug("Creating High Planner instance")

        # Id for plan and plan count:
        self._plan_n = 0

        # Open High Planner configuration
        # Includes which solver and adapter to use and 
        cfg_path = HP_CONFIG_PATH / HP_config_file
        with open(cfg_path) as file:
            self.config = yaml.safe_load(file)

        # Instanciate solver
        solver_name = self.config["solver"]["name"]
        self.logger.debug(f"Creating High Planner Solver {solver_name}")
        self.solver: HighPlannerSolver = self._load_solver(solver_name, get_logger)

        # Instanciate Adapter
        adapter_cfg = {
                "cfg_file": self.config["adapter"]["adapter_cfg_file"], 
                "cfg_dir" : HP_CONFIG_PATH / "adapter_config",
                "get_logger"  : get_logger
                }
        
        if self.config["adapter"]["name"]:
            adapter_name = self.config["adapter"]["name"]
            self.HP_adapter : HighPlannerAdapter = self._load_adapter(adapter_name, adapter_cfg, get_logger)
        else:
            self.HP_adapter : HighPlannerAdapter = HighPlannerAdapter(**adapter_cfg)

        self.logger.info("High Planner instanced")

    # Main functions:
    def process_high_planner_call(self, hp_call : HighPlannerCall):
        self.logger.debug("Processing new planning call")
        replan_start = perf_counter_ns()

        # Adapt information received into solvers input format
        problem = self.HP_adapter.adapt_info2problem(hp_call)
        self.logger.debug(f"Problem adapted: {problem}")

        adapt_in_finish = perf_counter_ns()
        adapt_in_ms = (adapt_in_finish - replan_start) / 1e6

        # Plan task asignations using configured solver
        solution = self.solver.solve_task_allocation(**problem)
        self.logger.debug(f"Solution received: {solution}")

        algo_finish = perf_counter_ns()
        algo_ms = (algo_finish - adapt_in_finish ) / 1e6

        # Adapt solver output into systems assignment format
        solution_dict = self.HP_adapter.adapt_solution2assigment(solution,hp_call)
        assignments = solution_dict["assignments"]

        self.logger.info(f"Assigment sended: {assignments}")

        adap_out_finish = perf_counter_ns()
        adap_out_ms = (adap_out_finish - algo_finish) / 1e6

        # Check if there is assigments:
        if len(assignments) == 0:
            self.logger.warning("No assignments returned from solver.")
        else:
            self._plan_n += 1
            # Send assignments to agents 
            self.send_assigments(assignments, self._plan_n)

        send_finish = perf_counter_ns()
        send_ms = (send_finish - adap_out_finish) / 1e6

        total_ms = (send_finish - replan_start)/ 1e6
        # Show metrics:

        self.logger.info(f"REPLAN_COST : adapt_in_ms={adapt_in_ms:.5f} algo_ms={algo_ms:.5f} adapt_out_ms={adap_out_ms:.5f} send_ms={send_ms:.5f} " \
                         f"total_ms={total_ms:.5f} overhead_ms={(total_ms - algo_ms):.5f}  n_assign={len(assignments)}")
        #self.logger.info(f"Planning completed: assignments={len(assignments)}, duration={finnish - start} ms")
        #self.logger.debug(f"Assigments: {assignments}")

    # Comunications:
    def receive_high_planner_call(self):
        """ Receive a request to replan from Mission Manager.
         Comunications are implemented by derived clases  """
        pass


    def send_assigments(self, assignments):
        """ Send task assigment to agent.
         Comunications are implemented by derived clases  """
        pass

    # Internal functions:
    def _load_solver(self, solver_name : str, get_logger ) -> HighPlannerSolver:
        module = importlib.import_module(
            f".solvers.{solver_name}",
            package=__package__
        )

        solver_class = getattr(module, solver_name)

        if not issubclass(solver_class, HighPlannerSolver):
            raise TypeError(
                f"Solver '{solver_name}' must inherit from HighPlannerSolver"
            )

        return solver_class(get_logger=get_logger)

    def _load_adapter(self, adapter_name : str , adapter_cfg, get_logger) -> HighPlannerAdapter:
        module = importlib.import_module(
            f".adapters.{adapter_name}",
            package=__package__
        )

        adapter_class = getattr(module, adapter_name)

        if not issubclass(adapter_class, HighPlannerAdapter):
            raise TypeError(
                f"Adapter '{adapter_name}' must inherit from HighPlannerAdapter"
            )

        return adapter_class(**adapter_cfg, get_logger=get_logger)
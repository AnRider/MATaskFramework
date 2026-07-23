# IMPORTS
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

    def __init__(self, planner_adapter_cfg : PlannerAdapterConfig):
        self.adapter_cfg : PlannerAdapterConfig = planner_adapter_cfg 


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
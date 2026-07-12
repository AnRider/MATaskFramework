# IMPORTS
# internal modules
from core.src.task_base import TaskInstance
from core.src.agent_base import AgentInstance
from core.src.assigment_base import TaskAssigment
from high_planner.src.high_planner_data_base import SolverProblem, SolverSolution, PlannerAdapterConfig



class HighPlannerAdapter(PlannerAdapterConfig):
    """
    High Planner Adapter

    The main function of this module is to adapt information between mission state and description, both tasks and agents,
    and the High Planner Solver input and output data.
    """

    def adapt_info2problem(task_list : list[TaskInstance], agents_list : list[AgentInstance]):
        """ """
        problem : SolverProblem

        return problem
    
    def adapt_solution2assigment(solution : SolverSolution):
        """ """
        assigments: list[TaskAssigment]


        return assigments


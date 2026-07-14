# IMPORTS
# internal modules
from core.task_base import TaskInstance
from core.agent_base import AgentInstance
from core.assigment_base import TaskAssigment
from high_planner.high_planner_data_base import SolverProblem, SolverSolution, PlannerAdapterConfig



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


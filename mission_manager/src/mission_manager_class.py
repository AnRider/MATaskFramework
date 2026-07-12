"""
Mission Manager module (MM)

The main function of this module is monitor and update the mission state,
both of tasks and agents in the system, and call the High Planner module 
to create a new mission plan.
"""

# IMPORTS
# standard libraries 
from dataclasses import dataclass, field

# internal modules
from core.src.common.time_types import Time
from core.src.task_base import TaskInstance
from core.src.agent_base import AgentInstance
from planning_policy import PlanningPolicy

# AUXILIAR DATA CLASSES
@dataclass
class MissionProperties:
    """ Description of global mission constrains or parameters """
    mission_deadline : Time

# MAIN CLASS
class MissionManager:
    """ Stores a list of tasks info and a list of agents info """
    tasks_list : list[TaskInstance]
    agents_list : list[AgentInstance]
    mission_properties : MissionProperties = field(default_factory=MissionProperties)
    planning_policy : PlanningPolicy

    # Comunications are implemented by derived clases or external adapters.

    # Planning:
    def check_plan_policy():
        """ Checks the info received from agents and compare it to the 
        events that trigger replanning """

    # Task list changes:
    def create_task():
        """ Create a new task during runtime """

    def modificate_task():
        """ Modificate a task description or propieties during runtime """

    # state updates:
    def update_agent_state(agent : AgentInstance):
        """ Update an agent state during runtime """

    def update_task_state(task : TaskInstance):
        """ Update an tasks state during runtime """
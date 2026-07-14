from core.agent_base import *
from core.task_base import *

description = AgentDescription(model_name='agente_base')
description.add_agent_capacity('transportador')
print(description)

task = AgentInstance(agent_id=1,
                     agent_description= description)
print(task)



description = TaskDescription(model_name='base')
description.add_agent_requirement('transportador')
print(description)

properties = TaskProperties(deadline_time = 10)
print(properties)

task = TaskInstance(task_id = 1,
                    task_description = description,
                    task_properties= properties)
print(task)

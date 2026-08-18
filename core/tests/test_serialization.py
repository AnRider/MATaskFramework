# IMPORTS
# standard libraries 
from rich import print
from time import perf_counter_ns

# internal modules
from core.agent_base import AgentRuntimeState, AgentStatus, AgentInstance, AgentDescription
from core.communication_base import AgentUpdate

agent_state = AgentRuntimeState(agent_status= AgentStatus.EXECUTING, current_task=5, current_role="hola")
#original = AgentUpdate(3,agent_state)
description = AgentDescription("base",["robot"])
original = AgentInstance(2,description,agent_state)

print(f"Original: {original}")

start = perf_counter_ns()
json = original.to_json()
finnish = perf_counter_ns()
print(f"Converted: {json}")
print(f"Time spent: {finnish - start} ns")


start = perf_counter_ns()
#recoved = AgentUpdate.from_json(json)
recoved = AgentInstance.from_json(json)
finnish = perf_counter_ns()
print(f"Recoved: {recoved}")
print(f"Time spent: {finnish - start} ns")

import random
from pathlib import Path
import yaml
from datetime import datetime

SCENARIOS_DIR = Path(__file__).resolve().parent.parent  # scenarios/src/


def unique_dir(parent: Path, name: str) -> Path:
    """Crea la carpeta; si existe, añade (1), (2)"""
    path = parent / name
    k = 1
    while path.exists():
        path = parent / f"{name}({k})"
        k += 1
    path.mkdir(parents=True)
    return path


def create_scenario(out_dir: Path, file_name: str, num_tasks: int,
                    num_agents: int, area_side: float, seed: int,
                    params: dict) -> Path:
    rng = random.Random(seed)
    half = area_side / 2.0

    header = (
        f"# file: {file_name}.yaml\n"
        f"# seed: {seed}\n"
        f"# num_tasks: {num_tasks}\n"
        f"# num_agents: {num_agents}\n"
        f"# area_side: {area_side}\n"
        f"# max_tries: {params['max_tries']}\n"
        f"# created: {datetime.now().isoformat(timespec='seconds')}\n\n"
    )

    tasks_list = [
            {
                "task_id": j + 1,
                "task_description": {
                    "model_name": params["task_model"],
                    "agent_requirements": [{"role": r} for r in params["task_roles"]],
                    "location": [round(rng.uniform(-half, half), 3),
                                round(rng.uniform(-half, half), 3)],
                },
                "task_properties": {
                    "max_tries": params["max_tries"]
                },
            }
            for j in range(num_tasks)
        ]

    agents_list = [
        {
            "agent_id": i + 1,
            "agent_description": {
                "model_name": params["agent_model"],
                "role_capacities": list(params["agent_roles"]),
            },
        }
        for i in range(num_agents)
    ]

    scenario = {"tasks_list": tasks_list, "agents_list": agents_list}

    out_file = out_dir / f"{file_name}.yaml"
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(header)
        yaml.safe_dump(scenario, f, sort_keys=False, allow_unicode=True)
    return out_file

def create_scenarios(exp_name: str, repetitions: int,   # Identification and number of repetitios
                     num_tasks: int, num_agents: int,   # Experiment size
                     params: dict,                      # Rest of info
                     area_side: float, 
                     base_seed: int = 0) -> Path:
    """Wrapper: mismo escenario repetido con semillas distintas, misma carpeta."""
    out_dir = unique_dir(SCENARIOS_DIR, exp_name)
    for n in range(repetitions):
        seed = base_seed + n
        create_scenario(out_dir, f"{exp_name}_t{num_tasks}_a{num_agents}_{n}",
                        num_tasks, num_agents, area_side, seed, params)
    return out_dir


if __name__ == "__main__":
    params = {
        # Tasks
        "task_model": "Basic_task",
        "task_roles": ["basic"],
        "max_tries": 1,

        # Agents
        "agent_model": "Basic_agent",
        "agent_roles": ["basic"],
    }
    folder = create_scenarios(exp_name="P3_basic_big", repetitions=5,
                              num_tasks=25, num_agents=10,
                              area_side=20.0, params=params,
                              base_seed=752149)
    print(f"Escenarios en: {folder}")
"""
Log analysis for results: Gantt diagram, computational replanning costs and monitoring costs.

Launch and save log: ros2 launch ... 2>&1 | tee ~/TFG/logs/run1.log
Analyse logs:   python analyze_logs.py run1.log [run2.log ...] [--out results/]
"""
import argparse, re, traceback
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

COLORS = {"SUCCESS": "tab:green", "FAILURE": "tab:red", "UNFINISHED": "tab:gray"}

HEAD    = re.compile(r"\[INFO\] \[(\d+)\.(\d+)\] \[[^\]]+\]: (.*)")   # ROS logger header (has timestamp)
PREFIX  = re.compile(r"^\[[\w-]+\] ")                                  # "[node-N] " prefix of prints (no timestamp)
KV      = re.compile(r"(\w+)=(\S*)")                                   # \S* allows empty values
CALL_MS = re.compile(r"call_ms\s*:\s*([\d.]+)")
REPLAN_PARTS = ["prep_ms", "adapt_in_ms", "adapt_out_ms", "send_ms", "comm_ms"]
NEEDS_TIME = {"TASK_STARTED", "TASK_FINISHED", "call_ms", "REPLAN_COST"}


def parse_log(path):
    t_start = t_end = t_inst = t_first = t_last = None
    open_, tasks, prep, costs, monitor, n_replans = {}, [], [], [], [], None
    t_calls, t_recv = [], []   # MM publish / HP receive timestamps, paired by order for communication time aproximation
    viol = crash = 0

    for line in open(path, errors="replace"):
        m = HEAD.search(line)
        if m:
            t = int(m[1]) * 10**9 + int(m[2].ljust(9, "0")[:9])     # Get timestamp in ns
            text = m[3].strip()
            t_first = t_first or t      # Fist timestamp found
            t_last = t
        else:
            t, text = None, PREFIX.sub("", line.strip())
        if not text:
            continue
        name, kv = text.split(maxsplit=1)[0], dict(KV.findall(text))

        viol  += "INVARIANT VIOLATION" in line
        crash += "Traceback" in line

        # Check required times 
        if t is None and name in NEEDS_TIME:
            print(f"WARNING: {name} no timestamp, ignoring: {text[:80]}")
            continue

        # Mission start and finish
        if "Mission Manager instanced" in text and t:
            t_inst = t
        elif name == "MISSION_STARTING" and t:
            t_start = t
        elif name == "MISSION_ENDING" and t:
            t_end = t

        # Task duration and outcome
        elif name == "TASK_STARTED":
            open_[(int(kv["agent_id"]), int(kv["task_id"]))] = t
        elif name == "TASK_FINISHED":
            key = (int(kv["agent_id"]), int(kv["task_id"]))
            if key in open_:
                tasks.append(dict(task=key[1], agent=key[0], start=open_.pop(key),
                                  end=t, outcome=kv["outcome"]))
            else:
                print(f"WARNING: TASK_FINISHED without TASK_STARTED: {key}")

        # Replan costs for each replan
        elif name == "call_ms":
            prep.append((t, float(CALL_MS.search(text)[1])))
        elif name == "REPLAN_COST":
            costs.append((t, {k: float(v) for k, v in kv.items()}))

        # Monitor cost media
        elif name == "MONITOR_COST":
            monitor.append({k: float(v) for k, v in kv.items()})
        elif name == "NUM_REPLAN":
            n_replans = int(re.search(r"\d+", text)[0])

        # Communication time aprox
        elif "Calling High Planner" in text and t:
            t_calls.append(t)
        elif "Planner call received" in text and t:
            t_recv.append(t)

    t0 = t_start or t_inst or t_first
    if t0 is None:
        raise ValueError("no timestamps found in log")
    
    completed = t_end is not None
    if not completed:                       # crashed or hung run
        t_end = t_last
        print("WARNING: no MISSION_ENDING, using last timestamp found (incomplete excecution)")

    rel = lambda t: (t - t0) / 1e9
    makespan = rel(t_end)

    # Tasks started but not finished before the end of the mission
    for (agent, task), ts in open_.items():
        tasks.append(dict(task=task, agent=agent, start=ts, end=t_end, outcome="UNFINISHED"))
        print(f"WARNING: task {task} (agent {agent}) without TASK_FINISHED, marked as unfinished")

    if not tasks:
        raise ValueError("no tasks found in log")

    # --- Tasks (Gantt) ---
    tk = pd.DataFrame(tasks)
    tk["start"], tk["end"] = tk.start.map(rel), tk.end.map(rel)
    tk["dur"] = tk.end - tk.start

    # --- Replans: paired by order, call_ms (Mission Manager) <-> REPLAN_COST (High Planner) ---
    counts = (len(prep), len(costs), len(t_calls), len(t_recv))
    if len(set(counts)) > 1:
        print(f"WARNING: call_ms/REPLAN_COST/Calling/received = {counts} (emparejado no fiable)")
    n = min(counts)
    rp = pd.DataFrame([c for _, c in costs[:n]])
    rp = rp.rename(columns={"total_ms": "hp_total_ms"}).drop(columns=["overhead_ms"], errors="ignore")
    rp.insert(0, "id", range(1, n + 1))
    rp["t_s"] = [rel(t) for t, _ in costs[:n]]
    rp["prep_ms"] = [p for _, p in prep[:n]]
    rp["t_decision_s"] = [rel(tp) - p / 1000 for (tp, p) in prep[:n]]          # time since start of each descition of replaning, before starting call
    rp["comm_ms"] = [(r - c) / 1e6 for c, r in zip(t_calls[:n], t_recv[:n])]   # publish -> receive_call
    rp["replan_total_ms"] = rp.prep_ms + rp.comm_ms + rp.hp_total_ms
    rp["overhead_ms"] = rp.replan_total_ms - rp.algo_ms

    mon = monitor[-1] if monitor else {}
    flags = dict(violaciones=viol, crash=bool(crash), completada=completed)
    return tk, rp, mon, makespan, (n_replans if n_replans is not None else n), flags


def plot_gantt(tk, rp, out_png):
    ags = sorted(tk.agent.unique())
    top = max(ags) + 0.4                       # upper edge of the bars
    fig, ax = plt.subplots(figsize=(10, 2.5 + 0.5 * len(ags)))
    for r in tk.itertuples():
        ax.broken_barh([(r.start, r.dur)], (r.agent - 0.4, 0.8), edgecolor="k",
                       color=COLORS.get(r.outcome, "tab:gray"))
        ax.text(r.start + r.dur / 2, r.agent, f"T{r.task}", ha="center", va="center",
                color="white", fontsize=9, fontweight="bold")
 
    for i, r in enumerate(rp.itertuples()):    # alterna la altura para que no se pisen
        y0 = top + (0.9 if i % 2 == 0 else 0.55)
        ax.annotate("", xy=(r.t_decision_s, top), xytext=(r.t_decision_s, y0),
                    arrowprops=dict(arrowstyle="-|>", color="black", lw=1.2))
        ax.text(r.t_decision_s, y0 + 0.05, f"R{r.id}", ha="center", va="bottom", fontsize=8)
    ax.set_ylim(min(ags) - 0.6, top + 1.2)
    ax.set_yticks(ags)
    ax.set_yticklabels([f"Agent {a}" for a in ags])
    ax.set_xlabel("Tiempo (s)")
    ax.grid(axis="x", alpha=.3)
    present = [o for o in COLORS if o in set(tk.outcome)]
    ax.legend(handles=[Patch(facecolor=COLORS[o], edgecolor="k", label=o.capitalize()) for o in present],
              loc="lower right", fontsize=8)
    fig.tight_layout()
    fig.savefig(out_png, dpi=200)
    plt.close(fig)


def plot_replan(rp, out_png):
    fig, ax = plt.subplots(figsize=(8, 4))
    rp.set_index("id")[REPLAN_PARTS].plot.bar(stacked=True, ax=ax)
    tops = rp[REPLAN_PARTS].sum(axis=1)
    for x, (top, n) in enumerate(zip(tops, rp.n_assign.astype(int))):
        ax.text(x, top, f"n={n}", ha="center", va="bottom", fontsize=8)
    ax.set_ylim(0, max(50, tops.max() * 1.1))     # fixed 50 ms scale so runs are comparable
    ax.set_xlabel("Replanificación")
    ax.set_ylabel("ms")
    fig.tight_layout()
    fig.savefig(out_png, dpi=200)
    plt.close(fig)



def compute_costs(tk, rp, mon, makespan, n_replans):
    busy = tk.groupby("agent").dur.sum()
    agents = pd.DataFrame({"tareas": tk.groupby("agent").size(),
                           "ocupado_s": busy, "utilización": busy / makespan})

    final = tk.sort_values("start").groupby("task").outcome.last()
    summary = {"makespan_s": makespan,
               "n_tareas": len(final),
               "n_intentos": len(tk),
               "intentos_medios": len(tk) / len(final),
               "n_sin_terminar": int((tk.outcome == "UNFINISHED").sum()),
               "tasa_éxito": (final == "SUCCESS").mean(),
               "n_replans": n_replans,
               "replan_total_mean_ms": rp.replan_total_ms.mean(),
               "replan_total_max_ms": rp.replan_total_ms.max(),
               "algo_mean_ms": rp.algo_ms.mean(),
               "overhead_mean_ms": rp.overhead_ms.mean(),
               "overhead_max_ms": rp.overhead_ms.max(),  
               **{f"monitor_{k}": v for k, v in mon.items()}}
    return summary, agents

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("logs", nargs="+")
    ap.add_argument("--out", default="results")    # output folder for the batch
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    rows = []
    for log in args.logs:
        scen = re.sub(r"^\d{8}_\d{6}_", "", Path(log).stem)   # strip timestamp prefix if present
        run = out / scen
        run.mkdir(parents=True, exist_ok=True)
        try:
            tk, rp, mon, makespan, n_rep, flags = parse_log(log)
            plot_gantt(tk, rp, run / "gantt.png")
            plot_replan(rp, run / "replan.png")
            tk.to_csv(run / "tasks.csv", index=False)
            rp.to_csv(run / "replans.csv", index=False)
            summary, agents = compute_costs(tk, rp, mon, makespan, n_rep)
        except Exception as e:
            traceback.print_exc()
            print(f"ERROR {scen}: {type(e).__name__}: {e}")
            rows.append({"escenario": scen, "completada": False, "error": str(e)})
            continue

        summary.update(flags)
        pd.Series(summary).to_csv(run / "summary.csv")
        agents.to_csv(run / "agents.csv")
        rows.append({"escenario": scen, **summary})

        print(f"\n=== {scen} ===")
        print(pd.Series(summary).round(3).to_string())
        print(agents.round(3).to_string())

    pd.DataFrame(rows).to_csv(out / "batch_summary.csv", index=False)
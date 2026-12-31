"""Read-only planning example. Prints JSON and never dispatches a task."""
import argparse
import json
from graphlib import TopologicalSorter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def unique(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError(f"duplicate key {key}")
        data[key] = value
    return data


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"), object_pairs_hook=unique)


def validate(tasks, done):
    graph = {}
    for t in tasks:
        key = t["id"]
        if not key or key in graph:
            raise ValueError(f"bad or repeated ID {key}")
        for field in ("role", "title", "output", "accept", "negative"):
            if not t[field].strip():
                raise ValueError(f"{key} missing {field}")
        needs = t["needs"]
        if not isinstance(needs, list) or len(set(needs)) != len(needs):
            raise ValueError(f"{key} invalid prerequisites")
        graph[key] = set(needs)
    if not graph or done - graph.keys():
        raise ValueError("empty graph or unknown completed task")
    for key, parents in graph.items():
        if parents - graph.keys() or (key in done and parents - done):
            raise ValueError(f"{key} unknown or unmet prerequisite")
    tuple(TopologicalSorter(graph).static_order())
    return [t for t in tasks if t["id"] not in done and graph[t["id"]] <= done]


def check_examples(tasks):
    by_id = {t["id"]: t for t in tasks}
    plan = load("starter.vplan.json")
    requirements = {r["id"]: r["text"] for r in plan["requirements"]}
    if not requirements or set(requirements) != {i for item in plan["items"] for i in item["proves"]}:
        raise ValueError("verification links differ")
    for key, text in requirements.items():
        if text != by_id[key]["accept"]:
            raise ValueError(f"requirement drift {key}")
    for cpu in ("picorv32", "serv"):
        example = load(cpu + ".json")
        control = example["control"]
        expected = {"uart0": (0x40000000, 1), "timer0": (0x40001000, 2),
                    "gpio0": (0x40002000, 3), "intc0": (0x40003000, None)}
        if cpu == "serv":
            expected["uart1"] = (0x40004000, 4)
        actual = {d["name"]: (control["base"] + d["slot"] * control["slot_bytes"], d.get("irq"))
                  for d in control["devices"]}
        if example["cpu"] != cpu or actual != expected or len(control["devices"]) != len(expected):
            raise ValueError(f"{cpu} fixture drift")


def enrich(tasks, native):
    routes = load("orchestration/workflow-mapping.json")
    capabilities = load("orchestration/capability-mapping.json")
    skills = load("orchestration/skill-mapping.json")
    matrix = load("verification/regression-matrix.json")
    ids = {t["id"] for t in tasks}
    if any(set(table) != ids for table in (routes, capabilities, skills)):
        raise ValueError("incomplete routing table")
    expected = [{"task": t["id"], "check": t["accept"], "mutation": t["negative"],
                 "artifact": t["output"]} for t in tasks]
    if [{k: v for k, v in row.items() if k != "cadence"} for row in matrix] != expected:
        raise ValueError("regression matrix drift")
    if native:
        from nirmaan.company import build_organization
        from nirmaan.orchestrator import Orchestrator

        org = build_organization()
        planner = Orchestrator(org)
    for task in tasks:
        key = task["id"]
        route = routes[key]
        if not (HERE / route["architecture"]).is_file():
            raise ValueError(f"{key} missing architecture")
        task.update(route=route, capability=capabilities[key], requested_skills=skills[key])
        if not native:
            continue
        if capabilities[key] not in org.capabilities or set(skills[key]) - org.skills.keys():
            raise ValueError(f"{key} unknown capability or skill")
        if route["planner_preview"] is None:
            continue
        state = planner.plan(route["requirement"]).state
        if state.project.workflows != (route["planner_preview"],):
            raise ValueError(f"{key} unexpected workflow {state.project.workflows}")
        explicit = {s for stage in state.tasks.values() for s in stage.skills}
        task["preview"] = dict(features=state.project.analysis.features,
                               workflows=state.project.workflows,
                               stage_skills=sorted(explicit),
                               requested_but_not_explicit=sorted(set(skills[key]) - explicit))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--done", nargs="*", default=[], help="assumed complete for planning only")
    parser.add_argument("--task", help="show a single ready task")
    parser.add_argument("--native", action="store_true", help="check the parent routes in memory")
    parser.add_argument("--slices", choices=["P0.1"], help="preview local children, assuming parent readiness")
    args = parser.parse_args()
    try:
        manifest = load("tasks.json")
        if manifest["version"] != 1:
            raise ValueError("unknown task format")
        tasks = manifest["tasks"]
        validate(tasks, set())
        check_examples(tasks)
        enrich(tasks, args.native)
        children = load("orchestration/p0-slices.json")
        validate(children["tasks"], set())
        if children["parent"] != "P0.1" or len(children["tasks"]) != 12:
            raise ValueError("P0.1 slice drift")
        if args.slices:
            tasks = children["tasks"]
        ready = validate(tasks, set(args.done))
        if args.task:
            ready = [t for t in ready if t["id"] == args.task]
            if not ready:
                raise ValueError("task unknown, complete or blocked")
        print(json.dumps({"task_count": len(tasks), "ready": ready}, indent=2))
    except (ImportError, KeyError, ValueError, OSError, TypeError, AttributeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

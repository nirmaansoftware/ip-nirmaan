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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--done", nargs="*", default=[], help="assumed complete for planning only")
    parser.add_argument("--task", help="show a single ready task")
    args = parser.parse_args()
    try:
        manifest = load("tasks.json")
        if manifest["version"] != 1:
            raise ValueError("unknown task format")
        tasks = manifest["tasks"]
        ready = validate(tasks, set(args.done))
        check_examples(tasks)
        if args.task:
            ready = [t for t in ready if t["id"] == args.task]
            if not ready:
                raise ValueError("task unknown, complete or blocked")
        print(json.dumps({"task_count": len(tasks), "ready": ready}, indent=2))
    except (KeyError, ValueError, OSError, TypeError, AttributeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

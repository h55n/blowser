#!/usr/bin/env python3
"""Check blueprint fixture links without changing state or granting approval."""

import csv
import json
import re
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicated key: {key}")
        result[key] = value
    return result


def index(rows, key, pattern):
    result = {}
    for row in rows:
        name = row.get(key)
        require(isinstance(name, str) and re.fullmatch(pattern, name), f"invalid {key}: {name!r}")
        require(name not in result, f"duplicated {key}: {name}")
        result[name] = row
    return result


def validate(work_rows, case_rows, device_rows, state, plans):
    work = index(work_rows, "id", r"B\d{2}")
    cases = index(case_rows, "case_id", r"B\d{2}-[12]")
    devices = index(device_rows, "id", r"D[1-8]")
    require(set(work) == {f"B{i:02d}" for i in range(1, 43)}, "work IDs differ from blueprint")
    require(set(devices) == {f"D{i}" for i in range(1, 9)}, "device IDs differ from blueprint")
    require(state.get("schema") == 1 and set(state["tasks"]) == set(work), "state task IDs differ")
    require(set(cases) == {f"{key}-{i}" for key in work for i in (1, 2)}, "case IDs differ from blueprint")

    edges = {}
    for key, row in work.items():
        require(re.fullmatch(r"P[0-6]", row["phase"]), f"{key}: invalid phase")
        require(re.fullmatch(r"R(?:10|[1-9])", row["requirement"]), f"{key}: invalid requirement")
        deps = row["depends_on"].split()
        require(len(deps) == len(set(deps)), f"{key}: duplicated dependency")
        require(set(deps) <= set(work), f"{key}: unknown dependency")
        edges[key] = deps

        actual = {f"{key}-1", f"{key}-2"}
        declared = state["tasks"][key]["cases"]
        require(len(declared) == 2 and set(declared) == actual, f"{key}: state cases differ")
        for cid in sorted(actual):
            case = cases[cid]
            require(case["work_id"] == key and case["requirement"] == row["requirement"], f"{cid}: case link differs")
            require(case["action"].strip() and case["expected"].strip(), f"{cid}: empty evidence target")
            line = f"- [ ] {cid} · {case['action']} → {case['expected']}"
            checked = line.replace("- [ ]", "- [x]", 1)
            require(line in plans[key].splitlines() or checked in plans[key].splitlines(), f"{cid}: plan case differs")

    visiting, done = set(), set()
    def visit(key):
        require(key not in visiting, f"{key}: dependency cycle")
        if key in done:
            return
        visiting.add(key)
        for dep in edges[key]:
            require(work[dep]["phase"] <= work[key]["phase"], f"{key}: dependency crosses into a later phase")
            visit(dep)
        visiting.remove(key)
        done.add(key)
    for key in sorted(work):
        visit(key)
    return len(work), len(cases), sum(map(len, edges.values())), len(devices)


def load(root):
    def rows(path):
        with (root / path).open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream))
    work = rows("ops/work.csv")
    cases = rows("qa/cases.csv")
    devices = rows("qa/devices.csv")
    state = json.loads((root / "ops/state.json").read_text(encoding="utf-8"), object_pairs_hook=unique_pairs)
    ids = set(index(work, "id", r"B\d{2}"))
    plans = {key: (root / "tests" / "cases" / key / "PLAN.md").read_text(encoding="utf-8") for key in ids}
    return work, cases, devices, state, plans


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    work, cases, edges, devices = validate(*load(root))
    print(f"Fixture links valid: {work} work packages, {cases} cases, {edges} dependencies, {devices} device definitions.")

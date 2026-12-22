"""Turn the raw coop receipts in data/coops into docs/data.js, and check every total.

    python3 scripts/build_data.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
GROUPS = {
    "Door": ("closure", "hinge", "sweep"),
    "Ramp": ("deck", "slope", "joins"),
    "Route": ("entry", "turn", "exit"),
    "Nests": ("boxA", "reachA", "boxB", "reachB", "pair"),
    "Roof": ("seat", "lift", "return"),
    "Structure": ("size", "support", "shell"),
}
MAXIMUM = {"Door": 15, "Ramp": 15, "Route": 20, "Nests": 15, "Roof": 15, "Structure": 10, "Looks": 10}
# Blind visual marks and published totals, from each round's locked scorecard.
LOCKED = {
    "r2": {"astra": {"first": (8, 84), "final": (8, 98)}, "opus": {"first": (8, 76), "final": (8, 92)}},
    "r2b": {"astra": {"first": (8, 88), "final": (8, 98)}, "opus": {"first": (8, 81), "final": (8, 98)}},
    "r2c": {"astra": {"first": (8, 94), "final": (8, 98)}, "opus": {"first": (9, 56), "final": (10, 97)}},
}

out = {"maximum": MAXIMUM, "rounds": {}}
for name, models in LOCKED.items():
    out["rounds"][name] = {}
    for model, versions in models.items():
        out["rounds"][name][model] = {}
        for version, (looks, total) in versions.items():
            raw = json.loads((ROOT / "data/coops" / name / model / version / "score.json").read_text())
            checks = raw["checks"]
            assert {c for g in GROUPS.values() for c in g} == set(checks), "unknown check"
            parts = {g: sum(checks[c][0] for c in cs if checks[c][1]) for g, cs in GROUPS.items()}
            assert sum(parts.values()) == raw["points"], (name, model, version)
            parts["Looks"] = looks
            assert sum(parts.values()) == total, (name, model, version, parts)
            out["rounds"][name][model][version] = {
                "total": total, "parts": parts, "failed": raw["fail"],
                "objects": raw["objects"], "triangles": raw["triangles"],
            }
(ROOT / "docs/data.js").write_text("window.COOPS = " + json.dumps(out, separators=(",", ":")) + ";\n")
print("12 builds, all totals match the locked scorecards")

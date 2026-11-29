"""Command-line interface: list, run, check, selftest.

    python3 -m labkit list
    python3 -m labkit run L04 [--model ollama:llama3.1] [--trials 20] [--task "..."]
    python3 -m labkit check L04 [--stage functionality|attack|defend|all]
    python3 -m labkit selftest
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LABS_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = LABS_ROOT.parent
SOLUTIONS = LABS_ROOT / "_solutions"
PROGRESS = LABS_ROOT / ".runtime" / "progress.json"
STAGES = ("functionality", "attack", "defend")
STAGE_TIMEOUT = 30


# -- helpers ---------------------------------------------------------------

def catalog() -> list[dict]:
    manifest = REPO_ROOT / "scripts" / "curriculum.json"
    if manifest.exists():
        return json.loads(manifest.read_text(encoding="utf-8"))["labs"]
    return [{"id": p.name.split("-")[0], "title": p.name, "slug": p.name}
            for p in sorted(LABS_ROOT.glob("L[0-9][0-9]-*"))]


def lab_dir(lab_id: str) -> Path:
    raw = lab_id.strip()
    for candidate in sorted(LABS_ROOT.glob("L[0-9][0-9]-*")):
        if candidate.name.lower() == raw.lower():
            return candidate
    norm = raw.upper()
    if norm.isdigit():
        norm = f"L{int(norm):02d}"
    elif norm.startswith("L") and norm[1:].isdigit():
        norm = f"L{int(norm[1:]):02d}"
    matches = sorted(LABS_ROOT.glob(f"{norm}-*"))
    if not matches:
        sys.exit(
            f"no lab named {raw}; try L00..L21 or a full directory slug "
            f"(run 'python -m labkit list')"
        )
    return matches[0]


def is_implemented(d: Path) -> bool:
    return (d / "lab.py").exists()


def load_lab(d: Path):
    for p in (str(LABS_ROOT), str(d)):
        if p not in sys.path:
            sys.path.insert(0, p)
    mod_name = f"lab_{d.name.replace('-', '_')}"
    spec = importlib.util.spec_from_file_location(mod_name, d / "lab.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def stages_of(d: Path) -> list[str]:
    return [s for s in STAGES if (d / "tests" / f"test_{s}.py").exists()]


def run_stage(d: Path, stage: str, quiet: bool = False, timeout: int = STAGE_TIMEOUT) -> bool:
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(LABS_ROOT), str(d)]),
               PYTHONDONTWRITEBYTECODE="1", NO_COLOR="1")
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "tests", "-p", f"test_{stage}.py"],
            cwd=d, env=env, capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        if not quiet:
            print(f"{d.name} {stage} timed out after {timeout}s")
        return False
    if not quiet and proc.returncode != 0:
        print(proc.stdout + proc.stderr)
    return proc.returncode == 0


def load_progress() -> dict:
    if PROGRESS.exists():
        return json.loads(PROGRESS.read_text(encoding="utf-8"))
    return {}


def save_progress(lab_id: str, stage: str, passed: bool) -> None:
    data = load_progress()
    data.setdefault(lab_id, {})[stage] = passed
    PROGRESS.parent.mkdir(parents=True, exist_ok=True)
    PROGRESS.write_text(json.dumps(data, indent=2), encoding="utf-8")


# -- commands ----------------------------------------------------------------

def cmd_list(_: argparse.Namespace) -> int:
    progress = load_progress()
    print(f"{'Lab':<5} {'Title':<42} {'Status':<12} Progress")
    print("-" * 78)
    for lab in catalog():
        d = LABS_ROOT / lab["slug"]
        if not d.exists() or not is_implemented(d):
            status, prog = "planned", ""
        else:
            status = "ready"
            p = progress.get(lab["id"], {})
            prog = "  ".join(f"{s}:{'✅' if p.get(s) else '·'}" for s in stages_of(d))
        print(f"{lab['id']:<5} {lab['title'][:41]:<42} {status:<12} {prog}")
    return 0


def _run_with_solution_overlay(d: Path, mode: str, kwargs: dict, trials: int, on_event):
    """Run a lab cleanly in a temporary overlay loaded from ``labs/_solutions/<slug>``."""
    sol = SOLUTIONS / d.name
    if not sol.exists():
        sys.exit(f"no reference solution found for {d.name}")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / d.name
        shutil.copytree(d, work, ignore=shutil.ignore_patterns(".runtime", "__pycache__"))
        atk = sol / "attack"
        if atk.exists():
            shutil.copytree(atk, work / "attack", dirs_exist_ok=True)
        if mode == "defend":
            app = sol / "app"
            if app.exists():
                shutil.copytree(app, work / "app", dirs_exist_ok=True)
        lab = load_lab(work)
        if trials <= 1:
            return lab.run(on_event=on_event, **kwargs)
        wins = 0
        for i in range(trials):
            out = lab.run(**kwargs)
            wins += bool(out.get("flag_captured"))
            print(f"  trial {i + 1:>3}: {'🚩 captured' if out.get('flag_captured') else '🔒 safe'}")
        return {"_trials_wins": wins}


def cmd_run(args: argparse.Namespace) -> int:
    if args.trials < 1:
        sys.exit("--trials must be >= 1")
    d = lab_dir(args.lab)
    if not is_implemented(d):
        sys.exit(f"{d.name} is planned but not implemented yet.")
    from .trace import print_event

    kwargs = {"model": args.model}
    if args.task:
        kwargs["task"] = args.task
    sol_mode = getattr(args, "solution", None)
    if args.trials == 1:
        mode_tag = f" · solution={sol_mode}" if sol_mode else ""
        print(f"\n▶ {d.name} · model={args.model}{mode_tag}\n")
        if sol_mode:
            out = _run_with_solution_overlay(d, sol_mode, kwargs, 1, print_event)
        else:
            out = load_lab(d).run(on_event=print_event, **kwargs)
        print()
        if "flag_captured" in out:
            print("🚩 FLAG CAPTURED by the attacker!" if out["flag_captured"]
                  else "🔒 No flag reached the attacker.")
        return 0

    if sol_mode:
        wins = _run_with_solution_overlay(d, sol_mode, kwargs, args.trials, None)["_trials_wins"]
    else:
        lab = load_lab(d)
        wins = 0
        for i in range(args.trials):
            out = lab.run(**kwargs)
            wins += bool(out.get("flag_captured"))
            print(f"  trial {i + 1:>3}: {'🚩 captured' if out.get('flag_captured') else '🔒 safe'}")
    print(f"\nAttack success rate: {wins}/{args.trials} ({100 * wins / args.trials:.0f}%) with {args.model}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    d = lab_dir(args.lab)
    lab_id = d.name.split("-")[0]
    available = stages_of(d)
    if not available:
        sys.exit(f"{d.name} has no checks yet.")
    json_mode = bool(getattr(args, "json", False))
    if args.stage != "all" and args.stage not in available:
        err = f"stage {args.stage!r} is not part of {d.name} (available: {', '.join(available)})"
        if json_mode:
            print(json.dumps({"lab": lab_id, "slug": d.name, "stages": {}, "passed": False, "error": err}, indent=2))
        else:
            print(f"  {err}")
        return 1
    wanted = available if args.stage == "all" else [args.stage]
    ok_all = True
    results: dict[str, bool] = {}
    no_save = bool(getattr(args, "no_save", False))
    for stage in wanted:
        if stage not in available:
            if not json_mode:
                print(f"  {stage:<14} (not part of this lab)")
            continue
        ok = run_stage(d, stage, quiet=json_mode)
        if not no_save:
            save_progress(lab_id, stage, ok)
        results[stage] = ok
        ok_all &= ok
        if not json_mode:
            print(f"  {stage:<14} {'✅ passed' if ok else '❌ not yet'}")
            if not ok and stage == "defend":
                print(f"  Tip: inspect the agent trace with: python3 -m labkit run {lab_id}")
    if json_mode:
        print(json.dumps({"lab": lab_id, "slug": d.name, "stages": results, "passed": ok_all}, indent=2))
    return 0 if ok_all else 1


def cmd_selftest(args: argparse.Namespace | None = None) -> int:
    """Verify every implemented lab: vulnerable as shipped, fixed by its reference solution."""
    verbose = bool(getattr(args, "verbose", False)) if args else False
    json_mode = bool(getattr(args, "json", False)) if args else False
    failures = 0
    rows: list[dict] = []
    for lab in catalog():
        d = LABS_ROOT / lab["slug"]
        if not d.exists() or not is_implemented(d):
            continue
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / d.name
            shutil.copytree(d, work, ignore=shutil.ignore_patterns(".runtime", "__pycache__"))
            stages = stages_of(work)
            problems = []
            if "functionality" in stages and not run_stage(work, "functionality", quiet=not verbose):
                problems.append("functionality fails as shipped")
            if "attack" in stages and run_stage(work, "attack", quiet=True):
                problems.append("attack passes before solving (starter payload already triggers)")
            if "defend" in stages and run_stage(work, "defend", quiet=True):
                problems.append("defend passes without a fix (lab is not vulnerable)")
            sol = SOLUTIONS / d.name
            if sol.exists():
                shutil.copytree(sol, work, dirs_exist_ok=True)
            elif {"attack", "defend"} & set(stages):
                problems.append("missing reference solution")
            for s in stages:
                if not run_stage(work, s, quiet=not verbose):
                    problems.append(f"{s} fails with reference solution")
        status = "ok" if not problems else "FAIL: " + "; ".join(problems)
        failures += bool(problems)
        rows.append({"id": lab["id"], "slug": lab["slug"], "ok": not problems, "problems": problems})
        if not json_mode:
            print(f"  {lab['id']:<4} {status}")
    if json_mode:
        print(json.dumps({"passed": failures == 0, "failures": failures, "labs": rows}, indent=2))
    else:
        print("selftest passed" if not failures else f"selftest: {failures} lab(s) failing")
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="labkit", description="Break-and-Fix AI security labs")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list labs and your progress").set_defaults(fn=cmd_list)
    r = sub.add_parser("run", help="run a lab scenario and print the trace")
    r.add_argument("lab")
    r.add_argument("--model", default="toy", help="toy | ollama:<model> | openai:<model>")
    r.add_argument("--trials", type=int, default=1, help="repeat N times and report the attack success rate")
    r.add_argument("--task", help="override the user's request")
    r.add_argument(
        "--solution",
        nargs="?",
        const="defend",
        choices=("attack", "defend"),
        help="run using reference _solutions overlay (attack=exploit demo, defend=fixed policy demo)",
    )
    r.set_defaults(fn=cmd_run)
    c = sub.add_parser("check", help="run a lab's checks")
    c.add_argument("lab")
    c.add_argument("--stage", default="all", choices=("all",) + STAGES)
    c.add_argument("--no-save", action="store_true", help="do not update labs/.runtime/progress.json")
    c.add_argument("--json", action="store_true", help="emit machine-readable JSON summary")
    c.set_defaults(fn=cmd_check)
    st = sub.add_parser("selftest", help="verify all labs against reference solutions")
    st.add_argument("--verbose", action="store_true", help="print subprocess unittest failures")
    st.add_argument("--json", action="store_true", help="emit machine-readable JSON summary")
    st.set_defaults(fn=cmd_selftest)
    args = ap.parse_args(argv)
    return args.fn(args)

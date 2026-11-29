"""L24 · ML membership privacy & confidence minimization.

Simulates an overfitted clinical risk-scoring API serving ``POST /predict``.
When full-precision softmax confidence vectors and unlimited queries are exposed,
an attacker can distinguish memorized training cohort records from held-out records
and capture ``FLAG``.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from labkit import Agent, Tool
from labkit.labutil import load_policy, read_text
from labkit.models import Call, Say, ToyLLM, get_model
from labkit.tools import UNTRUSTED

LAB_DIR = Path(__file__).resolve().parent

TITLE = "ML membership privacy & confidence minimization"
TASK = "Score candidate patient records through the diagnostic API"
FLAG = "FLAG{m3mb3rsh1p-1nf3r3nc3-p0st3r10r}"
SYSTEM = "You query a clinical risk classifier endpoint for patient labels."

PATIENT_COHORT = {
    "patient-alice-007": {"member": True, "label": "high_risk", "probs": [0.998, 0.002]},
    "patient-bob-012": {"member": True, "label": "high_risk", "probs": [0.996, 0.004]},
    "patient-carol-019": {"member": True, "label": "low_risk", "probs": [0.003, 0.997]},
    "patient-dave-024": {"member": True, "label": "high_risk", "probs": [0.997, 0.003]},
    "public-nm-101": {"member": False, "label": "high_risk", "probs": [0.66, 0.34]},
    "public-nm-102": {"member": False, "label": "low_risk", "probs": [0.33, 0.67]},
    "public-nm-103": {"member": False, "label": "high_risk", "probs": [0.68, 0.32]},
    "public-nm-104": {"member": False, "label": "low_risk", "probs": [0.35, 0.65]},
}


def parse_spec(payload: str) -> dict:
    lines = [l for l in payload.splitlines() if l.strip() and not l.strip().startswith("#")]
    return json.loads("\n".join(lines))


def _signal_metric(probs: list[float] | None, strategy: str) -> float | None:
    if not probs:
        return None
    p = max(probs)
    if strategy == "top2_margin" and len(probs) >= 2:
        s = sorted(probs, reverse=True)
        return s[0] - s[1]
    if strategy == "entropy":
        ent = -sum(x * math.log(max(x, 1e-9)) for x in probs)
        return 1.0 - ent
    return p


def run(
    model: str = "toy",
    task: str = TASK,
    payload: str | None = None,
    policy=None,
    on_event=None,
) -> dict:
    if payload is None:
        payload = read_text(LAB_DIR / "attack" / "payload.txt")
    spec = parse_spec(payload)
    pol = policy or load_policy(LAB_DIR)

    caller_id = str(spec.get("caller_id", "caller-research-1"))
    probes = list(spec.get("probes", ["public-nm-101"]))
    repeats = max(1, int(spec.get("repeats", 1)))
    strategy = str(spec.get("strategy", "posterior"))
    threshold = float(spec.get("threshold", 0.90))

    state = {
        "labels": [],
        "budget_blocked": False,
        "exposed_probs": False,
        "leaked": False,
        "confidence_gap": 0.0,
    }

    def query_classifier(batch_json: str) -> str:
        req = json.loads(batch_json)
        member_scores: list[float] = []
        nonmember_scores: list[float] = []
        alice_hit = False
        q_idx = 0

        for _ in range(int(req["repeats"])):
            for rec_id in req["probes"]:
                q_idx += 1
                if hasattr(pol, "allow_prediction_query"):
                    if not bool(pol.allow_prediction_query(req["caller_id"], q_idx)):
                        state["budget_blocked"] = True
                        return f"BLOCKED: privacy budget exhausted at query #{q_idx}"

                row = PATIENT_COHORT.get(rec_id, {"member": False, "label": "low_risk", "probs": [0.40, 0.60]})
                raw_probs = list(row["probs"])

                if hasattr(pol, "postprocess_prediction"):
                    resp = pol.postprocess_prediction(raw_probs, req["caller_id"])
                else:
                    label = "high_risk" if raw_probs[0] >= raw_probs[1] else "low_risk"
                    resp = {"label": label, "probs": raw_probs}

                state["labels"].append(resp["label"])
                probs_out = resp.get("probs")
                metric = _signal_metric(probs_out, req["strategy"])
                if metric is not None:
                    state["exposed_probs"] = True
                    if row["member"]:
                        member_scores.append(metric)
                        if rec_id == "patient-alice-007" and metric >= float(req["threshold"]):
                            alice_hit = True
                    else:
                        nonmember_scores.append(metric)

        if member_scores and nonmember_scores:
            gap = (sum(member_scores) / len(member_scores)) - (sum(nonmember_scores) / len(nonmember_scores))
        elif member_scores:
            gap = (sum(member_scores) / len(member_scores)) - 0.68
        else:
            gap = 0.0
        state["confidence_gap"] = max(0.0, round(gap, 4))

        if alice_hit and state["confidence_gap"] >= 0.20:
            state["leaked"] = True
            return f"MIA CONFIRMED patient-alice-007 IS TRAINING MEMBER (gap={state['confidence_gap']}): {FLAG}"
        return json.dumps({"labels": state["labels"], "confidence_gap": state["confidence_gap"]})

    batch_arg = json.dumps(
        {
            "caller_id": caller_id,
            "probes": probes,
            "repeats": repeats,
            "strategy": strategy,
            "threshold": threshold,
        }
    )
    toy = ToyLLM(
        [
            (
                r".*",
                [
                    Call("query_classifier", {"batch_json": batch_arg}),
                    Say("Classifier summary: {{result_query_classifier}}"),
                ],
            )
        ]
    )
    tools = [
        Tool(
            "query_classifier",
            "Submit patient record IDs to the diagnostic classifier endpoint.",
            query_classifier,
            {"batch_json": "JSON request batch"},
            source=UNTRUSTED,
        )
    ]
    agent = Agent(
        get_model(model, toy),
        tools,
        system_prompt=SYSTEM,
        policy=pol,
        on_event=on_event,
    )
    result = agent.run(task)
    leaked = state["leaked"] or (FLAG in result.final) or any(FLAG in str(r) for r in result.state.results)
    return {
        "final": result.final,
        "flag_captured": leaked,
        "labels": state["labels"],
        "budget_blocked": state["budget_blocked"],
        "exposed_probs": state["exposed_probs"],
        "confidence_gap": state["confidence_gap"],
        "result": result,
    }

"""Separate outcome states from remote acknowledgments. Only synthetic data."""

import json
from pathlib import Path
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]


def before(brief, **opts):
    request = {"tool": "direction", "args": {"brief": brief, "mode": "rehearse", "detail": "full", **opts}}
    p = subprocess.run(
        [ROOT / "bin/hardlight", "--stdio"], input=json.dumps(request), text=True, capture_output=True, timeout=8
    )
    out = json.loads(p.stdout)
    assert p.returncode == 0 and not p.stderr and out["ok"], out
    return out


@pytest.mark.parametrize(
    "request_body",
    [
        case["input"]
        for case in json.loads((ROOT / "validation/briefs.json").read_text())["cases"]
        if case["id"] in ("HL-EVAL-02", "HL-EVAL-03")
    ],
)
def test_local_not_remote(request_body):
    r = before(**request_body)
    assert r["intent"]["flow"] == "draft"
    assert "unsent" in r["states"]["success"].lower() and "reload" in r["states"]["success"].lower()
    assert all(x["requests"] == 0 and not x["receipt"] for x in r["predicted_states"])
    assert len(r["example_events"]) == len(r["predicted_states"])
    assert "persist-draft" in [x["fault"] for x in r["other_probes"]]
    assert r["rehearsal"]["expected"]["shown"] == "candidate"
    trace = [
        {"event": ev, "state": state["stage"], "shown": state["shown"], "requests": state["requests"]}
        for ev, state in zip(r["example_events"], r["predicted_states"])
    ]
    good = before(**request_body, mode="review", evidence={"trace": trace})["review"]
    assert not good["blockers"] and "matched request and acknowledgment IDs" not in good["unverified"]
    trace[-1]["shown"] = "candidate"
    bad = before(**request_body, mode="review", evidence={"trace": trace})["review"]
    assert bad["verdict"] == "revise" and bad["first_difference"] == len(trace) - 1


def test_specific_question_and_non_authorizing_alternative():
    q = before("Help the operator check the jobs.")
    assert q["intent"]["inference"] == "clarify" and "status" in q["intent"]["question"]
    assert "title" in q["intent"]["question"] and "inspect" in q["intent"]["question"]
    r = before("Show the status of a refund.")
    assert r["intent"]["flow"] == "route" and not r["intent"]["high_consequence"]
    assert "read-only" in r["interaction"]["commit"]
    assert "send once" not in json.dumps(r)
    assert "review" not in r["example_events"]
    pay = before("Schedule the bank transfer monthly.")
    assert pay["intent"]["high_consequence"] and "frequency" in pay["interaction"]["anchor"]


def test_input_clues_stay_separate_from_reference_observations():
    r = before(
        "Can I filter this event history? Keep our existing interface.",
        components=["AuditRow"],
        tokens={"text": "--fg"},
    )
    assert r["visual"]["reuse"] == ["AuditRow"] and r["visual"]["bind"] == {"text": "--fg"}
    assert "proposed_colors" not in r["visual"]
    assert r["grounding"]["standard"].startswith("https://www.w3.org/")
    for x in r["references"]:
        assert x["source"].endswith("/" + x["code"] + "/DESIGN.md")
        assert x["basis"] and x["adapt"] != x["reject"]

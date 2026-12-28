"""Relevance, transparency and release-resource checks through the real bindings."""

import json
from pathlib import Path
import subprocess

import pytest

from hardlight.direction import make_direction
from hardlight.library import get_reference
from hardlight._abi import call

ROOT = Path(__file__).resolve().parents[1]


def test_exact_filter_survives_an_empty_result():
    query = get_reference(query="transparent swipe picker", app="Bevel")
    assert query["ok"] and query["matched"] == 0 and query["results"] == []
    assert query["near"][0]["code"] == "1641945550"
    assert query["near"][0]["missing"] == ["transparent"]
    assert all(x["app"] == "Bevel" for x in query["near"])
    bogus = get_reference(query="glitterwidget", app="Bevel")
    assert bogus["ok"] and not bogus.get("near") and not bogus["results"]
    other = get_reference(query="swipe picker", app="No such app")
    assert not other["results"] and not other.get("near")
    assert not get_reference(code=" 1365151233")["ok"]


def test_neighbors_and_descriptive_visual_terms():
    assert get_reference(query="dark swipe picker")["results"][0]["code"] == "1641945550"
    assert get_reference(query="waveform scrub")["results"][0]["code"] == "1365151233"
    assert get_reference(query="tap to zoom")["matched"] >= 1
    assert get_reference(query="swipe picker", limit=2) == call(
        "reference", {"query": "swipe picker", "topic": "index", "limit": 2}
    )
    assert not call("reference", {"query": "search", "topic": "style"})["ok"]
    related = get_reference(related_to="1365151233")
    assert related["ok"] and related["matched"] >= 1
    assert all(r["code"] != "1365151233" for r in related["results"])
    if related["scope"] == "curated":
        assert all("Shared" in r["match_reason"] and "Linked from" not in r["match_reason"] for r in related["results"])
    assert not get_reference(code="1365151233", related_to="1365151233")["ok"]


def test_rehearsal_carries_an_executable_observation_contract():
    for q in [
        "Choose a sound.",
        "Pay a bill on an unstable connection.",
        "Leave a session-only note.",
        "Compare two plans",
        "Search the issue tracker.",
        "Save a draft.",
    ]:
        p = make_direction(q, mode="rehearse", detail="full")
        fields = p["implementation"]
        assert p["intent"]["flow"] in ("guarded", "request", "draft", "route", "local")
        assert p["interaction"]["anchor"] == fields["keep_visible"]
        assert fields["bind_to"] and fields["structure"] and fields["before_commit"]
        assert fields["paint_checks"] and len(fields["paint_checks"]) == 2
        pairs = call("contrast", {"pairs": fields["paint_checks"]})
        assert pairs["ok"] and all(pair["status"] == "pass" for pair in pairs["pairs"])
        trace = fields["probe"]
        assert [o["event"] for o in trace] == p["rehearsal"]["events"]
        assert trace[-1]["state"] == p["rehearsal"]["expected"]["stage"]
        assert fields["predicted"] is True
        # Synthetic self-consistency only. A predicted path never certifies a build.
        review = make_direction(q, mode="review", evidence={"trace": trace})["review"]
        assert review["verdict"] == "partial" and not review["blockers"]
    p = make_direction(
        "Choose a sound.", mode="rehearse", detail="full", tokens={"text": "--ink"}, components=["MixRow"]
    )
    assert p["implementation"]["bind_to"] == "MixRow"
    assert "var(--ink)" in p["implementation"]["css"] and "#" not in p["implementation"]["css"]
    assert "paint_checks" not in p["implementation"] and "proposed_colors" not in p["visual"]
    assert "implementation" not in make_direction("Choose a sound.", mode="rehearse", detail="cue")
    assert "implementation" not in make_direction("Just make it pop.", mode="rehearse", detail="full")


@pytest.mark.parametrize("term", ["lookup", "rehearse", "review"])
def test_partial_resources_do_not_shrink_the_scope(tmp_path, term):
    path = tmp_path / "data"
    path.mkdir()
    records = json.loads((ROOT / "data/evidence.json").read_text())
    (path / "evidence.json").write_text(json.dumps(records[:-1]))
    (path / "atlas.json").write_bytes((ROOT / "data/atlas.json").read_bytes())
    out = (
        call("reference", {"query": "swipe"}, base=tmp_path)
        if term == "lookup"
        else call(
            "direction",
            {"mode": term, "brief": "Choose a sound", **({"evidence": {}} if term == "review" else {})},
            base=tmp_path,
        )
    )
    assert not out["ok"] and "evidence.json" in out["error"]


def test_binding_rejects_foreign_request_identity_and_recovers():
    t = [
        {"event": "review", "state": "review"},
        {"event": "commit", "state": "pending", "request_id": "A"},
        {"event": "timeout", "state": "unknown"},
        {"event": "check", "state": "checking", "request_id": "B"},
    ]
    res = make_direction("Pay an invoice", mode="review", evidence={"trace": t})
    assert res["review"]["verdict"] == "revise" and res["review"]["first_difference"] == 3
    t[-1]["request_id"] = "A"
    assert make_direction("Pay an invoice", mode="review", evidence={"trace": t})["review"]["verdict"] == "partial"
    user = make_direction("Select a photograph", mode="rehearse", tokens={"text": "--字"})
    assert not user["ok"]


def test_each_code_keeps_the_same_provenance():
    cards = json.loads((ROOT / "data/evidence.json").read_text())
    assert len({r["code"] for r in cards}) == len(cards) == 120
    for c in cards:
        p = subprocess.run(
            [ROOT / "bin/hardlight", "query", "--code", c["code"]], capture_output=True, timeout=7, check=True
        )
        exact = json.loads(p.stdout)
        assert exact["matched"] == 1
        item = exact["results"][0]
        assert (item["kind"], item["app"], item["legacy"]) == (c["kind"], c["app"], c["legacy"])
        assert item["adapt"] == c["borrow"] and item["reject"] == c["reject"] and item["basis"] == c["basis"]
        assert item["source"].endswith("/" + c["code"] + "/DESIGN.md")

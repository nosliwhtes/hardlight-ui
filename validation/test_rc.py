"""Synthetic fixtures at the real Python/Hermes and process boundaries."""

import json
import os
from pathlib import Path
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
import sys

import pytest

from hardlight._abi import call, library_name, raw
from hardlight.brief import design_contract, validate_context, verification_matrix
from hardlight.direction import make_direction
from hardlight.inspection import inspect_project
from hardlight.library import get_reference

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / "bin" / "hardlight"
DATA = ROOT / "validation"


def native(*args, body=None, ok=True, binary=BIN, cwd=ROOT):
    run = subprocess.run([str(binary), *args], cwd=cwd, input=body, capture_output=True, timeout=10)
    assert run.returncode == (0 if ok else 1), (run.returncode, run.stderr[:280], run.stdout[:280])
    assert not run.stderr
    data = json.loads(run.stdout)
    assert data["ok"] is ok
    return data


@pytest.mark.parametrize("case", json.loads((DATA / "challenge.json").read_text()), ids=lambda r: r["id"])
def test_declared_contract(case):
    out = make_direction(**case["input"], mode="rehearse")
    assert out["ok"], out
    intent = out["intent"]
    if "scene" in case:
        assert case["scene"] == intent["scene"]
    if "risk" in case:
        assert case["risk"] is intent["high_consequence"]
    if "motion_ms" in case:
        assert case["motion_ms"] == out["motion"]["settle_ms"]
    if "preserve" in case:
        assert intent["preserve"] is case["preserve"] and "proposed_colors" not in out["visual"]
    if "witness" in case:
        assert out["rehearsal"]["found"]
        assert case["witness"] in out["rehearsal"]["events"] or out["rehearsal"]["expected"]["stage"] == case["witness"]
        assert out["rehearsal"]["expected"] != out["rehearsal"]["counterexample"]
    if "refs" in case:
        assert [i["code"] for i in out["references"]] == case["refs"]
    if "guard" in case:
        expected = {"session": "in this view only", "proof": "unverified quotes"}[case["guard"]]
        assert expected in " ".join(intent["constraints"])
    assert not ("verdict" in out or "review" in out)


@pytest.mark.parametrize("case", json.loads((DATA / "adjacent.json").read_text()))
def test_adjacent(case):
    q = case["brief"]
    a = make_direction(q, mode="rehearse", detail="cue")
    b = native("rehearse", q, "--cue")
    assert a == b
    assert a["intent"]["scene"] == case["scene"]
    if "high" in case:
        assert a["intent"]["high_consequence"] is case["high"]
    if "preserve" in case:
        assert a["intent"]["preserve"] is case["preserve"]


def test_incumbent_styles_and_discovery():
    assert validate_context(None) == {}
    with pytest.raises(ValueError):
        validate_context({"foo": "bar"})
    assert len(design_contract(True)["decisions"]) == 7
    assert {row["status"] for row in verification_matrix()} == {"not_run"}
    assert get_reference(code="shots/0448")["results"][0]["code"] == "1365151233"
    assert not get_reference(code="shots/448")["ok"]
    assert not get_reference(code=1365151233)["ok"]
    assert get_reference(query="noactualmatchxyz")["matched"] == 0
    for section in ("shots", "appsites", "motion"):
        rows = get_reference(section=section, limit=8)
        assert rows["ok"] and 1 <= len(rows["results"]) <= 8
        assert all(item["section"] == section for item in rows["results"])
    for k in [True, 0, 9, 1.5, None]:
        assert not get_reference(query="slide", limit=k)["ok"]
    assert get_reference(code="1540973130")["results"][0]["inferred"] is True
    a = make_direction(
        "Pick a date", mode="rehearse", tokens={"text": "--ink", "space": "--step"}, components=["DateSlot"]
    )
    assert a["visual"]["authority"] == "retain" and a["visual"]["bind"]["text"] == "--ink"
    assert "proposed_colors" not in a["visual"] and a["visual"]["reuse"] == ["DateSlot"]
    assert make_direction("Choose", styles=None)["ok"]
    assert not call("contrast", {"pairs": [{"foreground": "#fff", "background": "#000", "role": "ui", "label": None}]})[
        "ok"
    ]


@pytest.mark.parametrize(
    "payload",
    [
        b"",
        b"{",
        b"{}",
        b"{}{}",
        b"\xff",
        b"[]",
        b'{"tool":"reference","args":{"a":1,"a":2}}',
        b'{"tool":"reference","args":{"topic":"\\uDEAD"}}',
        b'{"tool":"inspect","args":{"root":true}}',
        b'{"tool":"cli","args":{"argv":["styles"]}}',
        b"[" * 200 + b"]" * 200,
    ],
)
def test_malformed_transport_then_recovery(payload):
    native("--stdio", body=payload, ok=False)
    assert native("styles")["styles"]


def test_large_and_unsupported_input(tmp_path):
    huge = b"x" * (2 * 1024 * 1024 + 1)
    native("--stdio", body=huge, ok=False)
    source = tmp_path / "large.json"
    source.write_bytes(huge)
    native("direction", "--input", source, ok=False)
    missing = tmp_path / "missing.json"
    native("navigation", "--input", missing, ok=False)
    assert not make_direction("x", mode="review", evidence={"text_ratio": float("nan")})["ok"]
    assert not make_direction("x", mode="review", evidence={"trace": []})["ok"]
    assert not make_direction("x", mode="review", evidence={"keyboard": None})["ok"]
    assert not make_direction("x", mode="rehearse", limit=True)["ok"]
    assert not make_direction("x", mode="rehearse", context={"tasks": ["\u00a0"]})["ok"]


def test_failure_is_not_an_empty_recommendation(tmp_path):
    home = tmp_path.resolve() / "fresh"
    shutil.copytree(ROOT / "bin", home / "bin")
    binary = home / "bin" / "hardlight"
    native("styles", binary=binary, ok=False)
    native("rehearse", "Pick a sound", binary=binary, ok=False)
    shutil.copytree(ROOT / "data", home / "data")
    assert native("rehearse", "Pick a sound", binary=binary)["references"]
    native("reference", "motion", binary=binary, ok=False)
    atlas = home / "data" / "atlas.json"
    atlas.write_text("{}")
    native("styles", binary=binary, ok=False)
    atlas.unlink()
    atlas.symlink_to(ROOT / "data" / "atlas.json")
    native("styles", binary=binary, ok=False)
    atlas.unlink()
    shutil.copyfile(ROOT / "data" / "atlas.json", atlas)
    (home / "local").mkdir()
    index = home / "local" / "open-ui.hlx"
    index.write_text("HLX1\twrong\n")
    native("query", "swipe", binary=binary, ok=False)
    index.unlink()
    assert native("query", "swipe", binary=binary)["scope"] == "curated"
    shutil.copytree(ROOT / "hardlight", home / "hardlight")
    name = library_name()
    (home / "bin" / name).unlink()
    run = subprocess.run([sys.executable, "-B", "-m", "hardlight", "styles"], cwd=home, capture_output=True, timeout=5)
    assert run.returncode == 1 and name in json.loads(run.stdout)["error"]


def test_scan_and_critique_boundaries(tmp_path):
    folder = tmp_path.resolve() / "web"
    folder.mkdir()
    for name in [
        "privatekey.js",
        "private_keys.ts",
        "secret-files.css",
        "password.CSS",
        "credentials.ts",
        "style.tokens.css",
        ".hidden.css",
    ]:
        (folder / name).write_text("--hidden: sample-must-not-leak;")
    (folder / "index.html").write_text(
        '<!-- <img> --><p>☀️Real</p><style>p:hover {transition: all; font-size:9px}</style>\n<img title=">">'
    )
    (folder / "theme.css").write_text(":root {--紙: ivory;}")
    (folder / "loop").symlink_to(folder, target_is_directory=True)
    os.mkfifo(folder / "stall.js")
    out = inspect_project(str(folder), critique=True)
    assert out["coverage"]["files_read"] == 2 and out["coverage"]["partial"]
    assert out["findings"][0]["line"] == 2
    assert {x["rule"] for x in out["design_findings"]} >= {"hover-only-action", "blanket-motion", "illegible-tiny-text"}
    assert "sample-must-not-leak" not in json.dumps(out)
    assert native("inspect", "web", "--critique", cwd=folder.parent) == out
    assert not inspect_project(str(folder / "loop" / "nested"))["ok"]
    assert not inspect_project(str(folder), max_files=False)["ok"]
    assert out["tokens"][0]["name"] == "--紙"
    (folder / "many.css").write_text("--x:1;" * 4300)
    capped = inspect_project(str(folder))
    assert len(capped["tokens"]) == 4096 and capped["coverage"]["budget_hit"]


def test_review_negative_vs_missing_and_recovered():
    t = [
        {"event": "review", "state": "review"},
        {"event": "commit", "state": "pending", "request_id": "A"},
        {"event": "timeout", "state": "unknown", "requests": 1},
        {"event": "retry", "state": "unknown", "requests": 1},
        {"event": "check", "state": "checking"},
        {"event": "ack", "state": "success", "receipt": True, "request_id": "A"},
    ]

    def result(e):
        return make_direction("Send money", mode="review", evidence=e)["review"]

    assert result({})["verdict"] == "unverified"
    assert result({"trace": t})["verdict"] == "partial"
    assert not result({"trace": t})["blockers"]
    bad = list(t)
    bad[2] = {**bad[2], "state": "success", "requests": 2}
    failing = result({"trace": bad, "text_ratio": 4.499, "motion_ms": 500})
    assert failing["first_difference"] == 2 and failing["verdict"] == "revise"
    assert result({"trace": t[:-1] + [{**t[-1], "request_id": "B"}]})["verdict"] == "revise"
    assert result({"trace": t, "keyboard": False})["verdict"] == "revise"
    assert result({"trace": t})["first_difference"] is None


def test_concurrent_real_library():
    jobs = [
        ("direction", {"brief": "Pick a date", "mode": "rehearse"}),
        ("reference", {"topic": "motion"}),
        ("contrast", {"pairs": [{"foreground": "#000", "background": "#fff", "role": "text"}]}),
        ("navigation", {"pages": [{"id": "x", "label": "X", "links": []}], "tasks": []}),
        ("inspect", {"root": str(ROOT / "tests" / "fixtures")}),
    ]
    baseline = [raw(*x) for x in jobs]
    assert all(json.loads(x)["ok"] for x in baseline)
    with ThreadPoolExecutor(8) as pool:
        assert list(pool.map(lambda x: raw(*x), jobs * 80)) == baseline * 80


def test_pipe_bad_frames_cannot_expand_scope(tmp_path):
    target = tmp_path.resolve() / "scope"
    target.mkdir()
    (target / "ok.html").write_text("<main>Ok</main>")
    (target / "out").symlink_to(target.parent, target_is_directory=True)
    (target / "side-door").symlink_to(target.parent, target_is_directory=True)
    meta = {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {}}

    def rpc(key, path):
        return json.dumps(
            {
                "jsonrpc": "2.0",
                "method": "tools/call",
                "params": {"_meta": meta, "name": "hardlight_inspect", "arguments": {"root": path}},
                "id": key,
            }
        ).encode()

    body = (
        b"\n".join([b"{", b"x" * 2097153, rpc(1, ".."), rpc(2, "/"), rpc(3, "out"), rpc(4, "side-door"), rpc(5, ".")])
        + b"\n"
    )
    p = subprocess.run([str(BIN), "mcp", "--root", str(target)], input=body, capture_output=True, timeout=10)
    assert p.returncode == 0 and not p.stderr
    result = [json.loads(line) for line in p.stdout.splitlines()]
    assert [r["error"]["code"] for r in result[:4]] == [-32700, -32600, -32602, -32602]
    assert result[4]["error"]["code"] == -32602  # excluded build folder before opening
    assert result[5]["result"]["isError"] and not result[6]["result"]["isError"]
    assert "symlink" in json.loads(result[5]["result"]["content"][0]["text"])["error"]
    assert json.loads(result[6]["result"]["content"][0]["text"])["coverage"]["files_read"] == 1

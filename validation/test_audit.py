"""Use real observations. No mocked browser report can establish a pass."""

import json
import os
from pathlib import Path
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
pytestmark = [
    pytest.mark.browser,
    pytest.mark.skipif(os.getenv("HARDLIGHT_BROWSER_TESTS") != "1", reason="Opt into isolated Chrome"),
]


def observe(file, directory):
    from hardlight.browser import audit_page

    r = audit_page(str(file), str(directory), executable=os.getenv("HARDLIGHT_CHROME"))
    assert r["ok"] and r["status"] == "complete", r.get("error")
    return json.loads((directory / "report.json").read_text())


def review_path(source, sidecar):
    raw = subprocess.run(
        [ROOT / "bin/hardlight", "review", "--input", source, "--report", sidecar], capture_output=True, timeout=8
    )
    assert not raw.stderr
    msg = json.loads(raw.stdout)
    assert msg["ok"] == (raw.returncode == 0) and raw.returncode in {0, 1}
    return msg


def test_transparent_surface_and_bad_paint_remain_distinct(tmp_path):
    page = tmp_path / "colors.html"
    page.write_text(
        """<!doctype html><html lang="en"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Contrast</title>
<style>body{margin:0;background:#fff;color:#000;min-height:100vh}p{margin:0;line-height:24px}#bad{color:#777}#layer{background:linear-gradient(#aaa,#fff)}#alpha{color:rgba(0,0,0,.5)}#label{background:#fff}#overlay{position:relative}#mask{position:absolute;inset:0;background:rgba(255,255,255,.3);pointer-events:none}</style>
<main><p id="good">Ink</p><p id="bad">Gray</p><p id="label">Direct</p><p id="alpha">Alpha</p><div id="layer"><p id="texture">Gradient</p></div><div id="overlay"><p id="hidden">Masked</p><i id="mask"></i></div></main>""",
        encoding="utf-8",
    )
    body = observe(page, tmp_path / "run")
    for capture in body["captures"]:
        rows = {a["id"]: a for a in capture["dom"]["contrast"]}
        assert rows["label"]["status"] == "pass" and rows["label"]["ratio"] == 21
        assert rows["good"]["status"] == "unknown" and rows["good"]["ancestor_estimate"]["ratio"] == 21
        assert rows["bad"]["status"] == "unknown" and rows["bad"]["ancestor_estimate"]["below_target"]
        for key in ["alpha", "texture", "hidden"]:
            assert rows[key]["status"] == "unknown" and "ancestor_estimate" not in rows[key]
    report = tmp_path / "run" / "report.json"
    r = review_path(ROOT / "examples/briefs/incident-desk.json", report)
    assert (
        r["verdict"] == "partial"
        and r["measured_paint"] == 3
        and r["ancestor_estimates"] == 6
        and len(r["check_manually"]) == 3
    )


def test_clean_capture_then_tamper_and_restore(tmp_path):
    source = ROOT / "examples/briefs/incident-desk.json"
    body = observe(ROOT / "tests/fixtures/browser-findings.html", tmp_path / "defects")
    original = tmp_path / "defects" / "report.json"
    r = review_path(source, original)
    assert r["verdict"] == "revise" and r["truncated_or_frames"] and r["measured_paint"] >= 6 and r["unknown_paint"] > 0
    assert any("low-contrast" in x for x in r["observations"])
    damaged = tmp_path / "changed.json"
    for change in [
        lambda x: x["captures"].pop(),
        lambda x: x["captures"][0].update(url="file:///other.html"),
        lambda x: x["captures"][1].update(name="wide"),
        lambda x: x["captures"][0]["dom"]["contrast"].clear(),
        lambda x: x["captures"][2]["dom"].update(reduced_motion=False),
        lambda x: x.update(status="failed"),
        lambda x: x["cleanup_errors"].append("timeout"),
        lambda x: x["captures"][0]["dom"]["coverage"].update(sampled_elements=999999),
    ]:
        one = json.loads(original.read_text())
        change(one)
        damaged.write_text(json.dumps(one))
        assert review_path(source, damaged)["ok"] is False
    assert review_path(source, original) == r
    assert body["status"] == "complete"

"""Probe the exported ABI and CLI with real buffers. No host discovery."""

import ctypes as c
import json
from pathlib import Path
import subprocess

import pytest

from hardlight._abi import library_name

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "op,args",
    [
        ("reference", {"query": "swipe picker", "limit": 1}),
        (
            "direction",
            {"mode": "rehearse", "detail": "full", "brief": "Review a transfer to Åsa on a flaky connection."},
        ),
        ("direction", {"mode": "review", "brief": "A session-only draft", "evidence": {"keyboard": False}}),
        ("contrast", {"pairs": [{"foreground": "#070707", "background": "#777777", "role": "text"}]}),
        ("navigation", {"pages": [{"id": "A", "label": "A", "links": []}], "tasks": []}),
        ("inspect", {"root": str(ROOT / "tests/fixtures"), "max_files": 2}),
        ("direction", {"mode": "rehearse", "brief": " \t "}),
    ],
)
def test_raw_buffers_and_real_launcher(op, args):
    lib = c.CDLL(str(ROOT / "bin" / library_name()))
    lib.hl_abi.restype = c.c_uint32
    assert lib.hl_abi() == 3
    fn = lib.hl_call
    fn.argtypes = [c.c_void_p, c.c_size_t, c.c_void_p, c.c_size_t, c.c_void_p, c.c_size_t]
    fn.restype = c.c_uint64
    path = str(ROOT).encode("utf-8")
    body = json.dumps({"tool": op, "args": args}, ensure_ascii=False).encode("utf-8")
    baseline = subprocess.run([str(ROOT / "bin/hardlight"), "--stdio"], input=body, capture_output=True, timeout=10)
    assert baseline.returncode == (0 if json.loads(baseline.stdout)["ok"] else 1) and not baseline.stderr
    want = baseline.stdout.removesuffix(b"\n")
    small = c.create_string_buffer(b"G" * len(want), len(want))
    # Every byte must survive even when the output misses by only one byte.
    n = fn(path, len(path), body, len(body), small, len(want) - 1)
    assert n == len(want) and small.raw == b"G" * len(want) and lib.blood_last_trap_code() == 0
    buf = c.create_string_buffer(b"R" * (n + 16), n + 16)
    assert fn(path, len(path), body, len(body), c.byref(buf, 8), n) == n
    assert lib.blood_last_trap_code() == 0 and buf.raw == b"R" * 8 + want + b"R" * 8


def test_bundled_css_checks_respect_measurement_limits():
    atlas = json.loads((ROOT / "data/atlas.json").read_text())
    pairs = [
        {
            "label": s["id"] + "/" + k,
            "foreground": s["palette"][k],
            "background": s["palette"]["canvas"],
            "role": "text" if k == "text" else "ui",
        }
        for s in atlas["styles"]
        for k in ("text", "accent")
    ]
    p = subprocess.run(
        [ROOT / "bin/hardlight", "--stdio"],
        input=json.dumps({"tool": "contrast", "args": {"pairs": pairs}}).encode(),
        capture_output=True,
        timeout=10,
        check=True,
    )
    records = json.loads(p.stdout)["pairs"]
    assert len(records) == 32 and all(x["status"] == "pass" and x["ratio"] >= x["threshold"] for x in records)
    assert {x["label"] for x in records} == {x["label"] for x in pairs}

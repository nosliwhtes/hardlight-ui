"""Compatibility binding for v0.2 callers and wheel-layout resource tests."""

import json
from pathlib import Path

if __package__:
    from ._abi import call, ROOT
else:  # Direct resource probes can point at a separate data tree, never a new binary.
    from hardlight._abi import call, ROOT

_PACKAGE = Path(__file__).resolve().parent
_BASE = ROOT if __package__ else (_PACKAGE if (_PACKAGE / "data").is_dir() else _PACKAGE.parent)
REFERENCE_TOPICS = tuple(
    json.loads((ROOT / "data" / "tools.json").read_text(encoding="utf8"))[0]["parameters"]["properties"]["topic"][
        "enum"
    ]
)


def get_reference(topic="index", style=None, **filters):
    if filters:
        if style is not None or topic != "index":
            return {"ok": False, "error": "Use a craft topic or discovery filters, not both"}
        return call("reference", filters, base=_BASE)
    return call("reference", {"topic": topic, "style": style}, base=_BASE)

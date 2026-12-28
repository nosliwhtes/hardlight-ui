"""Legacy Python imports, backed by the same Blood context validator."""

import json

from ._abi import ROOT, call

CONTEXT_SCHEMA = json.loads((ROOT / "data/tools.json").read_text(encoding="utf8"))[1]["parameters"]["properties"][
    "context"
]
CONTEXT_FIELDS = {name: item["description"] for name, item in CONTEXT_SCHEMA["properties"].items()}
MAX_CONTEXT_TEXT = 16000


def validate_context(context):
    response = call("validation", {"context": context})
    if not response.get("ok"):
        raise ValueError(response["error"])
    return response["context"]


def design_contract(preserve):
    return call("contract", {"preserve": preserve})


def verification_matrix():
    return call("matrix", {})

"""Legacy Python imports, backed by the same Blood context validator."""

from ._abi import call, tool_schemas

CONTEXT_SCHEMA = tool_schemas()[1]["parameters"]["properties"]["context"]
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

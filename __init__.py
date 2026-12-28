"""Classic Hermes Agent registration. No model, filesystem crawler, or design logic."""

import json
from collections.abc import Mapping
from pathlib import Path

if __package__:
    from .hardlight._abi import raw, tool_schemas
    from .hardlight import __version__ as __version__
else:
    from hardlight._abi import raw, tool_schemas
    from hardlight import __version__ as __version__

_ROOT = Path(__file__).resolve().parent
_SCHEMAS = tool_schemas(_ROOT)
_TOOLS = tuple(
    (
        x["name"],
        x["name"].removeprefix("hardlight_"),
        x["description"],
        x["parameters"]["properties"],
        tuple(x["parameters"]["required"]),
    )
    for x in _SCHEMAS
)


def _handler(tool):
    def handle(args, **kwargs):
        if not isinstance(args, Mapping):
            return json.dumps({"ok": False, "error": "Tool arguments must be an object"})
        return raw(tool, dict(args))

    return handle


def _command(raw_args="", **kwargs):
    return raw("command", {"text": raw_args})


def register(ctx):
    missing = [
        name
        for name in ("register_tool", "register_skill", "register_command")
        if not callable(getattr(ctx, name, None))
    ]
    if missing:
        raise RuntimeError("Hardlight UI requires callable Hermes plugin APIs: " + ", ".join(missing))
    skill = _ROOT / "skills" / "frontend-design" / "SKILL.md"
    if not skill.is_file():
        raise RuntimeError("Hardlight UI distribution is incomplete: missing skills/frontend-design/SKILL.md.")
    # A reused module can outlive a repair or an interrupted upgrade. Recheck
    # the immutable declaration and give each registration a fresh mapping.
    for schema in tool_schemas(_ROOT):
        tool = schema["name"].removeprefix("hardlight_")
        ctx.register_tool(
            name=schema["name"],
            toolset="hardlight",
            schema=schema,
            handler=_handler(tool),
            description=schema["description"],
            emoji="◈",
            requires_env=[],
            is_async=False,
            override=False,
        )
    ctx.register_skill(
        "frontend-design",
        skill,
        description="Turn a frontend request into a decision, a competing interaction and a recovery test.",
    )
    ctx.register_command(
        "hardlight",
        _command,
        description="Rehearse an interaction or list styles and version",
        args_hint="help|styles|version|<brief>",
        argument_mode="text",
    )
    prompt = getattr(ctx, "register_system_prompt_section", None)
    if callable(prompt):
        prompt(
            "hardlight-ui.discovery",
            'For frontend design, start with hardlight_direction(mode="rehearse", detail="cue", brief=the actual task). Preserve incumbent tokens. Test the counterexample, then use mode="review" with observed evidence. Load hardlight-ui:frontend-design for the workflow. References guide decisions; never treat static checks or model predictions as observed behavior.',
            position="after_memory",
            max_chars=600,
        )

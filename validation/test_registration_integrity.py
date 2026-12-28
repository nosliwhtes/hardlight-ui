"""A damaged tool declaration must advertise nothing, then recover on repair.

This tests the shipped Hermes entry, compatibility imports and the MCP executable.
The actual native-manager forced-discovery checks live in the external review kit.
"""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = (ROOT / "data/tools.json").read_bytes()
NAMES = [
    "hardlight_reference",
    "hardlight_direction",
    "hardlight_inspect",
    "hardlight_contrast",
    "hardlight_navigation",
]


@pytest.fixture
def release(tmp_path):
    root = tmp_path / "sample"
    for d in ("hardlight", "skills", "data"):
        shutil.copytree(ROOT / d, root / d)
    for f in ["__init__.py", "plugin.yaml"]:
        shutil.copyfile(ROOT / f, root / f)
    (root / "bin").mkdir()
    shutil.copy2(ROOT / "bin/hardlight", root / "bin/hardlight")
    return root


class Surface:
    def __init__(self):
        self.calls = []

    def register_tool(self, **kw):
        self.calls.append(kw["name"])

    def register_command(self, name, *args, **kw):
        self.calls.append(name)

    def register_skill(self, name, *args, **kw):
        self.calls.append(name)

    def register_system_prompt_section(self, name, *args, **kw):
        self.calls.append(name)


def activate(root, surface):
    name = "_hardlight_fixture"
    spec = importlib.util.spec_from_file_location(name, root / "__init__.py", submodule_search_locations=[str(root)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
        module.register(surface)
        return module
    finally:
        for entry in list(sys.modules):
            if entry == name or entry.startswith(name + "."):
                sys.modules.pop(entry)


def pipe(root):
    query = {
        "id": 1,
        "jsonrpc": "2.0",
        "method": "tools/list",
        "params": {
            "_meta": {
                "io.modelcontextprotocol/protocolVersion": "2026-07-28",
                "io.modelcontextprotocol/clientCapabilities": {},
            }
        },
    }
    return subprocess.run(
        [root / "bin/hardlight", "mcp", "--root", str(root)],
        input=json.dumps(query) + "\n",
        text=True,
        capture_output=True,
        timeout=4,
        cwd=root,
    )


def clean(root):
    surface = Surface()
    activate(root, surface)
    assert surface.calls == NAMES + ["frontend-design", "hardlight", "hardlight-ui.discovery"]
    response = pipe(root)
    assert response.returncode == 0 and not response.stderr
    result = json.loads(response.stdout)["result"]
    assert [row["name"] for row in result["tools"]] == NAMES


def mutation(kind):
    doc = json.loads(SCHEMAS)
    if kind == "empty":
        return b""
    if kind == "syntax":
        return b"{"
    if kind == "none":
        return b"[]"
    if kind == "partial":
        doc.pop()
    if kind == "duplicate":
        doc[2] = doc[0]
    if kind == "swap":
        doc.reverse()
    if kind == "mismatch":
        doc[1]["parameters"]["required"] = []
    if kind == "renamed":
        doc[3]["name"] = "hardlight_unknown"
    if kind == "same-size":
        return SCHEMAS.replace(b'"brief"', b'"brieF"', 1)
    if kind == "damaged-help":
        return SCHEMAS.replace(b"Use mode", b"Use node", 1)
    if kind == "invalid-utf8":
        return SCHEMAS[:-1] + b"\xff"
    if kind == "oversize":
        return b" " * 131073
    return json.dumps(doc).encode()


@pytest.mark.parametrize(
    "kind",
    [
        "absent",
        "empty",
        "syntax",
        "none",
        "partial",
        "duplicate",
        "swap",
        "mismatch",
        "renamed",
        "same-size",
        "damaged-help",
        "invalid-utf8",
        "oversize",
        "symlink",
        "linked-parent",
    ],
)
def test_none_or_all(release, kind):
    declaration = release / "data/tools.json"
    if kind == "linked-parent":
        declaration.parent.rename(release / "relocated")
        declaration.parent.symlink_to(release / "relocated", target_is_directory=True)
    elif kind == "symlink":
        declaration.unlink()
        declaration.symlink_to(ROOT / "data/tools.json")
    elif kind == "absent":
        declaration.unlink()
    else:
        content = mutation(kind)
        assert content != SCHEMAS
        declaration.write_bytes(content)
    surface = Surface()
    try:
        activate(release, surface)
        refused = False
    except (KeyError, IndexError, UnicodeError, ValueError, TypeError, OSError, RuntimeError) as error:
        refused = isinstance(error, RuntimeError) and "data/tools.json" in str(error) and "Restore" in str(error)
    result = pipe(release)
    assert (refused, surface.calls, result.returncode, result.stdout) == (True, [], 2, ""), (
        kind,
        refused,
        surface.calls,
        result.returncode,
        result.stdout[:100],
    )
    assert "data/tools.json" in result.stderr and "Restore" in result.stderr
    if kind == "linked-parent":
        declaration.parent.unlink()
        (release / "relocated").rename(declaration.parent)
    elif kind == "symlink":
        declaration.unlink()
    declaration.write_bytes(SCHEMAS)
    clean(release)


def test_same_process_does_not_reuse_a_previous_registration(release):
    valid = activate(release, Surface())
    path = release / "data/tools.json"
    path.write_bytes(b"[]")
    failed = Surface()
    with pytest.raises(RuntimeError, match="data/tools.json"):
        valid.register(failed)
    assert failed.calls == []
    path.write_bytes(SCHEMAS)
    good = Surface()
    valid.register(good)
    assert good.calls[:5] == NAMES


def test_non_regular_schema_does_not_block(release):
    file = release / "data/tools.json"
    file.unlink()
    os.mkfifo(file)
    child = subprocess.run(
        [
            sys.executable,
            "-IB",
            "-c",
            "import sys;sys.path.insert(0,sys.argv[1]);import hardlight.library",
            str(release),
        ],
        text=True,
        capture_output=True,
        timeout=4,
        cwd=release,
    )
    assert child.returncode and "Restore" in child.stderr and "data/tools.json" in child.stderr
    result = pipe(release)
    assert result.returncode == 2 and not result.stdout


def test_non_registration_data_does_not_mask_malformed_imports(release):
    (release / "data/tools.json").write_text("[{}]")
    for name in ["hardlight.brief", "hardlight.library"]:
        script = "import sys,importlib;sys.path.insert(0,sys.argv[1]);importlib.import_module(sys.argv[2])"
        child = subprocess.run(
            [sys.executable, "-IB", "-c", script, str(release), name],
            cwd=release,
            text=True,
            capture_output=True,
            timeout=4,
        )
        assert child.returncode != 0 and "Restore" in child.stderr and "data/tools.json" in child.stderr
    (release / "data/tools.json").write_bytes(SCHEMAS)
    clean(release)

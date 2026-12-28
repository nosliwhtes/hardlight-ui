"""PEP 517 packaging hook for the prebuilt Linux CLI binding, not an engine.

No compilation or installation on import. Build Blood explicitly with make first.
"""

import os
from pathlib import Path
import platform
import sys

ROOT = Path(__file__).resolve().parents[1]
WHEEL_NAME = "hardlight_ui-0.3.0rc2-py3-none-linux_x86_64.whl"
INFO = "hardlight_ui-0.3.0rc2.dist-info/"


def build_wheel(wheel_directory, config_settings=None, metadata_directory=None):
    from wheel.wheelfile import WheelFile

    if sys.platform != "linux" or platform.machine() != "x86_64":
        raise RuntimeError("This RC targets Linux x86-64 only.")
    os.environ.setdefault("SOURCE_DATE_EPOCH", "1798416000")
    payload = {}
    for suffix in [
        "__init__.py",
        "__main__.py",
        "_abi.py",
        "brief.py",
        "browser.py",
        "cli.py",
        "contrast.py",
        "direction.py",
        "inspection.py",
        "library.py",
        "navigation.py",
        "observe.js",
    ]:
        payload["hardlight/" + suffix] = ROOT / "hardlight" / suffix
    for rel in [
        "bin/libhardlight.so",
        "data/atlas.json",
        "data/evidence.json",
        "data/platform-features.json",
        "data/tools.json",
        "skills/frontend-design/SKILL.md",
    ]:
        payload["hardlight/" + rel] = ROOT / rel
    for topic in (
        "workflow navigation states typography color motion review systems browser layout platform performance".split()
    ):
        payload[f"hardlight/references/{topic}.md"] = ROOT / "references" / (topic + ".md")
    for name in ("LICENSE", "BLOOD-LICENSE"):
        payload[INFO + "licenses/" + name] = ROOT / name
    for target, path in payload.items():
        if not path.is_file() or path.is_symlink() or path.resolve() != path:
            raise RuntimeError(f"Refused incomplete or linked {target}. Run make native in a clean source tree.")
    meta = """Metadata-Version: 2.4
Name: hardlight-ui
Version: 0.3.0rc2
Summary: Blood interaction rehearsal and an offline frontend design toolkit
Requires-Python: >=3.10
License-Expression: MIT
License-File: LICENSE
License-File: BLOOD-LICENSE
Provides-Extra: browser
Requires-Dist: playwright>=1.50,<2; extra == "browser" and sys_platform == "linux"
"""
    with WheelFile(Path(wheel_directory) / WHEEL_NAME, "w") as file:
        for name, path in sorted(payload.items()):
            file.writestr(name, path.read_bytes())
        file.writestr(
            INFO + "WHEEL",
            "Wheel-Version: 1.0\nGenerator: hardlight-ui\nRoot-Is-Purelib: false\nTag: py3-none-linux_x86_64\n",
        )
        file.writestr(INFO + "METADATA", meta)
        file.writestr(INFO + "entry_points.txt", "[console_scripts]\nhardlight = hardlight.cli:main\n")
    return WHEEL_NAME


if __name__ == "__main__":
    print(build_wheel(sys.argv[1]))

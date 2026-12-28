"""PEP 517 packaging hook for the prebuilt native CLI binding, not an engine.

No compilation or installation on import. Build Blood explicitly with make first.
"""

import os
from pathlib import Path
import platform
import sys

ROOT = Path(__file__).resolve().parents[1]
INFO = "hardlight_ui-0.3.0.dist-info/"


def native_spec():
    """Return the one wheel tag and shared library name this host can build."""
    if sys.platform == "linux" and platform.machine() == "x86_64":
        return "linux_x86_64", "libhardlight.so"
    if sys.platform == "darwin" and platform.machine() == "arm64":
        return "macosx_11_0_arm64", "libhardlight.dylib"
    raise RuntimeError("Hardlight targets Linux x86-64 and macOS arm64 only.")


def build_wheel(wheel_directory, config_settings=None, metadata_directory=None):
    from wheel.wheelfile import WheelFile

    tag, library = native_spec()
    wheel_name = f"hardlight_ui-0.3.0-py3-none-{tag}.whl"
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
        "bin/" + library,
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
Version: 0.3.0
Summary: Blood interaction rehearsal and an offline frontend design toolkit
Requires-Python: >=3.10
License-Expression: MIT
License-File: LICENSE
License-File: BLOOD-LICENSE
Provides-Extra: browser
Requires-Dist: playwright>=1.50,<2; extra == "browser" and (sys_platform == "linux" or sys_platform == "darwin")
"""
    with WheelFile(Path(wheel_directory) / wheel_name, "w") as file:
        for name, path in sorted(payload.items()):
            file.writestr(name, path.read_bytes())
        file.writestr(
            INFO + "WHEEL",
            f"Wheel-Version: 1.0\nGenerator: hardlight-ui\nRoot-Is-Purelib: false\nTag: py3-none-{tag}\n",
        )
        file.writestr(INFO + "METADATA", meta)
        file.writestr(INFO + "entry_points.txt", "[console_scripts]\nhardlight = hardlight.cli:main\n")
    return wheel_name


if __name__ == "__main__":
    print(build_wheel(sys.argv[1]))

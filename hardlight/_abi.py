"""Hermes/CPython transport. The binary path belongs to this distribution only."""

import ctypes as c
from functools import lru_cache
import json
from pathlib import Path
import platform
import sys

PACKAGE = Path(__file__).resolve().parent
# A wheel has no sibling plugin manifest. A damaged wheel must not search
# generic site-packages/bin or borrow an unrelated package's native library.
ROOT = PACKAGE.parent if (PACKAGE.parent / "plugin.yaml").is_file() and not (PACKAGE / "data").is_dir() else PACKAGE
_REQUIRED = 3


@lru_cache(maxsize=1)
def _load():
    if sys.platform != "linux" or platform.machine() != "x86_64":
        raise OSError("This candidate requires Linux x86-64. No alternate engine runs.")
    binary = ROOT / "bin" / "libhardlight.so"
    if binary.parent.is_symlink() or binary.is_symlink() or not binary.is_file():
        raise OSError(
            "Missing local bin/libhardlight.so. Use the complete Linux archive or run make native in the reviewed plugin root before enabling."
        )
    lib = c.CDLL(str(binary))
    lib.hl_abi.argtypes = []
    lib.hl_abi.restype = c.c_uint32
    if lib.hl_abi() != _REQUIRED:
        raise OSError("Mismatched Hardlight native ABI. Restore a matching release.")
    lib.hl_call.argtypes = [c.c_char_p, c.c_size_t, c.c_char_p, c.c_size_t, c.c_void_p, c.c_size_t]
    lib.hl_call.restype = c.c_uint64
    lib.blood_last_trap_code.argtypes = []
    lib.blood_last_trap_code.restype = c.c_int32
    return lib


def _wire(value):
    # The json module silently turns Python tuples into arrays and numeric keys
    # into strings. Reject non-JSON shapes before the FFI instead of coercing them.
    if isinstance(value, tuple):
        raise TypeError("Expected a JSON array, not a tuple")
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError("Object keys must be strings")
            _wire(item)
    elif isinstance(value, list):
        for item in value:
            _wire(item)


def raw(tool, args, *, base=ROOT):
    """Synchronous; buffers never alias and stay alive across the CDLL boundary."""
    try:
        _wire(args)
        body = json.dumps(
            {"tool": tool, "args": args}, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).encode("utf8")
        if len(body) > 2 * 1024 * 1024:
            raise ValueError("JSON input must not exceed 2 MiB")
        path = str(base).encode("utf8")
        lib = _load()
        capacity = 65536
        for _ in range(2):
            buf = c.create_string_buffer(capacity)
            n = lib.hl_call(path, len(path), body, len(body), buf, capacity)
            trap = lib.blood_last_trap_code()
            if trap or not n:
                raise ValueError(f"Blood refused the request (trap {trap})")
            if n <= capacity:
                return buf[:n].decode("utf8")
            if n > 32 * 1024 * 1024:
                raise ValueError("Native response exceeds 32 MiB; reduce the request scope")
            capacity = n
        raise ValueError("Response size changed during inspection. Retry on a stable tree.")
    except (AttributeError, OSError, ValueError, TypeError, OverflowError, RecursionError) as error:
        return json.dumps(
            {"ok": False, "error": f"Invalid arguments or unavailable local resource: {error}"}, ensure_ascii=True
        )


def call(tool, args, *, base=ROOT):
    return json.loads(raw(tool, args, base=base))

"""Python entry point: one call to Blood, or the optional browser transport."""

import json
import sys

from ._abi import raw


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    response = raw("cli", {"argv": args})
    payload = json.loads(response)
    if args[:1] == ["browser"] and payload.get("ok") and payload.get("capture"):
        from .browser import audit_page

        payload = audit_page(**payload["capture"])
        response = json.dumps(payload, ensure_ascii=False, allow_nan=False)
    print(response)
    return 0 if payload.get("ok") is True else 1

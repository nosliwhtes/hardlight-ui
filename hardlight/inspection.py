import os

from ._abi import call


def inspect_project(root, max_files=120, **options):
    path = os.fspath(root) if isinstance(root, os.PathLike) else root
    return call("inspect", dict(root=path, max_files=max_files, **options))

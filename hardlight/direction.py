"""Compatibility transport for the public direction function."""

from ._abi import call


def make_direction(brief, surface="product", authority="greenfield", styles=None, context=None, **options):
    args = dict(brief=brief, surface=surface, authority=authority, context=context, **options)
    if styles is not None:
        args["styles"] = styles
    return call("direction", args)

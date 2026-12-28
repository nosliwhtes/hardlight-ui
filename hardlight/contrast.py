from ._abi import call


def check_contrast(pairs):
    return call("contrast", {"pairs": pairs})

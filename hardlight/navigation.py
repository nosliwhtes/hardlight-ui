from ._abi import call


def analyze_navigation(pages, tasks, home=None):
    return call("navigation", {"pages": pages, "tasks": tasks, "home": home})

import unittest
from importlib.util import find_spec


def needs(*packages: str):
    """Optional cross-checks against established libraries. The demos themselves need no packages."""
    return unittest.skipUnless(all(find_spec(p) for p in packages), "needs " + ", ".join(packages))

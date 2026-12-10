import pytest

from rover_sim import calibration, params
from rover_sim.model import Truth


@pytest.fixture(scope="session")
def p():
    return params.load()


@pytest.fixture(scope="session")
def report(p):
    """The whole calibration procedure, run once for the session."""
    return calibration.procedure(p, Truth())

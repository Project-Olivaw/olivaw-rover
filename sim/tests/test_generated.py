"""Generated files are part of the contract: the copies in the repository must be current."""
import json

from rover_sim import codegen, fixtures
from rover_sim.params import FIXTURES


def test_fixtures_are_current(p):
    for name, data in fixtures.build(p).items():
        on_disk = json.loads((FIXTURES / f"{name}.json").read_text())
        assert on_disk == json.loads(json.dumps(data)), f"fixtures/{name}.json is stale: uv run rover fixtures"


def test_firmware_constants_are_current(p):
    assert codegen.OUT.read_text() == codegen.render(p), "firmware/rover-params is stale: uv run rover codegen"


def test_fixture_shapes(p):
    data = fixtures.build(p)
    assert data["proto"]["odom"]["bytes"][0] == 1 and len(data["proto"]["odom"]["bytes"]) == 20
    assert len(data["proto"]["health"]["bytes"]) == 16
    assert any(step[3] is None for step in data["ekf"]["steps"]), "the gyro outage is part of the fixture"

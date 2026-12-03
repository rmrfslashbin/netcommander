"""Service schemas and services.yaml agree, and hassfest's rules hold."""
import os
import sys

import pytest
import voluptuous as vol
import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from custom_components.netcommander import (
    SERVICE_ALL_OUTLETS_SCHEMA,
    SERVICE_REBOOT_SCHEMA,
    SERVICE_TURN_OFF_SCHEMA,
    SERVICE_TURN_ON_SCHEMA,
)

SERVICES_YAML = os.path.join(
    os.path.dirname(__file__), "..", "custom_components", "netcommander", "services.yaml"
)

OUTLET_SCHEMAS = [SERVICE_TURN_ON_SCHEMA, SERVICE_TURN_OFF_SCHEMA, SERVICE_REBOOT_SCHEMA]


@pytest.mark.parametrize("schema", OUTLET_SCHEMAS)
def test_outlet_schema_accepts_device_and_outlet(schema):
    assert schema({"device_id": "abc123", "outlet_number": 1}) == {
        "device_id": "abc123",
        "outlet_number": 1,
    }


@pytest.mark.parametrize("schema", [*OUTLET_SCHEMAS, SERVICE_ALL_OUTLETS_SCHEMA])
def test_schema_requires_device(schema):
    with pytest.raises(vol.Invalid):
        schema({"outlet_number": 1} if schema is not SERVICE_ALL_OUTLETS_SCHEMA else {})


def test_all_outlets_schema_accepts_device():
    assert SERVICE_ALL_OUTLETS_SCHEMA({"device_id": "abc123"}) == {"device_id": "abc123"}


def test_services_yaml_uses_device_selector_not_target():
    with open(SERVICES_YAML) as f:
        services = yaml.safe_load(f)
    assert set(services) == {"turn_on", "turn_off", "reboot", "turn_on_all", "turn_off_all"}
    for name, spec in services.items():
        assert "target" not in spec, name
        field = spec["fields"]["device_id"]
        assert field["required"] is True, name
        assert field["selector"] == {"device": {"integration": "netcommander"}}, name

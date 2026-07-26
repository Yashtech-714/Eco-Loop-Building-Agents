"""Unit tests for SetpointInjector."""

import uuid

from shared.contracts.control import ControlAction, SetpointCommand
from src.engine.wrapper import PyEnergyPlusWrapper
from src.injector.setpoints import SetpointInjector


def test_setpoint_injection():
    """Verify SetpointInjector actuates zone thermostat setpoints and logs audit records."""
    wrapper = PyEnergyPlusWrapper()
    injector = SetpointInjector(wrapper=wrapper)

    sim_id = uuid.uuid4()
    action = ControlAction(
        simulation_id=sim_id,
        agent_decision_id=uuid.uuid4(),
        timestep=1,
        zone_setpoints=[
            SetpointCommand(zone_name="Thermal Zone 1", cooling_setpoint_c=23.5, heating_setpoint_c=20.0)
        ],
        fan_speed_fraction=0.8,
    )

    success = injector.inject_control_action(action)
    assert success is True
    assert injector.get_applied_setpoints()["Thermal Zone 1"] == 23.5
    assert len(injector.audit_log) == 1
    assert injector.audit_log[0].success is True

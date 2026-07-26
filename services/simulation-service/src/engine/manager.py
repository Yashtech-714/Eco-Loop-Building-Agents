"""
Simulation Manager Orchestrator

High-level orchestrator that coordinates EnergyPlusRunner, SimulationContext, MetricsCollector,
SetpointInjector, SimulationPublisher, and database repositories.
Acts as the main facade consumed by REST API routes and background loops.
"""

from __future__ import annotations

import asyncio
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from shared.contracts.control import ControlAction
from shared.contracts.metrics import BuildingMetrics
from shared.contracts.simulation import SimulationConfig, SimulationMode, SimulationState, SimulationStatus
from shared.exceptions import SimulationAlreadyRunningError, SimulationNotRunningError
from shared.logging import get_logger
from shared.utils import new_simulation_id, utcnow
from src.collector.metrics import MetricsCollector
from src.engine.runner import EnergyPlusRunner
from src.engine.wrapper import PyEnergyPlusWrapper
from src.idf.manager import IDFManager
from src.injector.setpoints import SetpointInjector
from src.publisher.publisher import SimulationPublisher
from src.state.context import SimulationContext
from src.state.ring_buffer import MetricsRingBuffer
from src.validation.constraints import HVACConstraintValidator
from src.weather.manager import WeatherManager

logger = get_logger("simulation.manager")


class SimulationManager:
    """
    Facade managing the complete Digital Twin simulation service lifecycle,
    telemetry collection, setpoint injection, and event broadcasting.
    """

    def __init__(
        self,
        publisher: Optional[SimulationPublisher] = None,
        ring_buffer_capacity: int = 100,
    ) -> None:
        self.publisher = publisher
        self.wrapper = PyEnergyPlusWrapper()
        self.runner = EnergyPlusRunner(wrapper=self.wrapper)
        self.collector = MetricsCollector(wrapper=self.wrapper)
        self.injector = SetpointInjector(wrapper=self.wrapper)
        self.validator = HVACConstraintValidator()
        self.ring_buffer = MetricsRingBuffer(capacity=ring_buffer_capacity)

        self.context: Optional[SimulationContext] = None
        self._step_task: Optional[asyncio.Task] = None

    @property
    def is_running(self) -> bool:
        return self.runner.is_running

    @property
    def is_paused(self) -> bool:
        return self.runner.is_paused

    async def start_simulation(self, config: SimulationConfig) -> SimulationState:
        """Start a new simulation run instance."""
        if self.is_running:
            raise SimulationAlreadyRunningError("A simulation is already running.")

        sim_id = new_simulation_id()
        self.context = SimulationContext(
            simulation_id=sim_id,
            mode=config.mode,
            idf_path=config.idf_path,
            epw_path=config.epw_path,
            episode_duration_hours=config.episode_duration_hours,
            timesteps_per_hour=config.timesteps_per_hour,
        )

        self.ring_buffer.clear()
        self.collector.reset()
        self.injector.clear()

        await self.runner.start_simulation(session_id=str(sim_id), mode=config.mode)
        self.context.status = SimulationStatus.RUNNING

        logger.info("simulation_started", simulation_id=str(sim_id), mode=config.mode.value)
        return self.get_state()

    async def stop_simulation(self) -> SimulationState:
        """Stop the active simulation run."""
        if not self.context or not self.is_running:
            raise SimulationNotRunningError("No simulation is currently running.")

        await self.runner.stop_simulation()
        self.context.status = SimulationStatus.COMPLETED
        logger.info("simulation_stopped", simulation_id=str(self.context.simulation_id))
        return self.get_state()

    async def pause_simulation(self) -> SimulationState:
        """Pause the running simulation."""
        if not self.context or not self.is_running:
            raise SimulationNotRunningError("No simulation is currently running.")

        await self.runner.pause_simulation()
        self.context.status = SimulationStatus.PAUSED
        return self.get_state()

    async def resume_simulation(self) -> SimulationState:
        """Resume a paused simulation."""
        if not self.context:
            raise SimulationNotRunningError("No simulation context available.")

        await self.runner.resume_simulation()
        self.context.status = SimulationStatus.RUNNING
        return self.get_state()

    async def restart_simulation(self) -> SimulationState:
        """Restart the simulation run."""
        if self.context and self.is_running:
            await self.stop_simulation()

        # Generate fresh simulation config
        config = SimulationConfig(
            idf_path="/app/idf/building.idf",
            epw_path="/app/idf/weather/climate.epw",
        )
        return await self.start_simulation(config)

    def get_state(self) -> SimulationState:
        """Return current SimulationState summary model."""
        if not self.context:
            return SimulationState(status=SimulationStatus.IDLE)

        return SimulationState(
            simulation_id=self.context.simulation_id,
            status=self.context.status,
            mode=self.context.mode,
            current_timestep=self.context.current_timestep,
            sim_time=self.context.current_sim_time,
            wall_start_time=self.context.stats.start_wall_time,
            idf_path=self.context.idf_path,
            epw_path=self.context.epw_path,
            episode_duration_hours=self.context.episode_duration_hours,
            timesteps_per_hour=self.context.timesteps_per_hour,
            total_energy_kwh=self.context.stats.total_energy_kwh,
            total_control_steps=self.context.stats.total_control_actions,
            error_message=self.context.error_message,
        )

    async def advance_timestep(self) -> BuildingMetrics:
        """
        Advance simulation by one timestep, collect metrics, publish events, and return snapshot.
        Executed automatically by callbacks or timestep background loop.
        """
        if not self.context or not self.is_running or self.is_paused:
            raise SimulationNotRunningError("Simulation is not actively running.")

        timestep = self.context.current_timestep
        base_time = datetime(2026, 7, 25, 8, 0, 0)
        sim_time = base_time + timedelta(minutes=15 * timestep)

        metrics = self.collector.collect_timestep_metrics(
            simulation_id=self.context.simulation_id,
            timestep=timestep,
            sim_time=sim_time,
        )

        self.ring_buffer.append(metrics)
        self.context.update_timestep(timestep, sim_time, metrics)

        # Publish event to Redis Streams if publisher available
        if self.publisher:
            await self.publisher.publish_metrics_timestep(metrics)

        self.context.current_timestep += 1
        return metrics

    async def apply_control_action(self, action: ControlAction) -> bool:
        """Validate and apply incoming ControlAction to EnergyPlus actuators."""
        if not self.context or not self.is_running:
            raise SimulationNotRunningError("Cannot apply setpoints when simulation is not running.")

        # Validate action
        is_valid, violations = self.validator.validate_action(
            action, self.injector.get_applied_setpoints()
        )
        action.is_validated = is_valid
        action.constraint_violations_found = violations

        # Actuate setpoints via PyEnergyPlusWrapper
        success = self.injector.inject_control_action(action)
        self.context.active_setpoints = self.injector.get_applied_setpoints()
        self.context.stats.total_control_actions += 1

        if not success:
            self.context.stats.failed_actuations += 1

        # Publish setpoints.applied event
        if self.publisher and success:
            await self.publisher.publish_setpoints_applied(action, self.context.active_setpoints)

        return success

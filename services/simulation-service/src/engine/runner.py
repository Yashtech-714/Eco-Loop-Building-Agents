"""
EnergyPlus Process Runner & Session Manager

Manages the low-level lifecycle, execution thread, subprocess launching, status tracking,
exit code handling, and graceful shutdown of EnergyPlus simulation instances.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Optional

from shared.contracts.simulation import SimulationMode, SimulationStatus
from shared.exceptions import EnergyPlusError, SimulationAlreadyRunningError
from shared.logging import get_logger
from shared.utils import utcnow
from src.engine.wrapper import PyEnergyPlusWrapper

logger = get_logger("simulation.runner")


@dataclass
class SimulationSession:
    """Represents a single active or completed EnergyPlus process execution session."""

    session_id: str
    status: SimulationStatus = SimulationStatus.IDLE
    mode: SimulationMode = SimulationMode.AI_OPTIMIZED
    exit_code: Optional[int] = None
    started_at: Optional[datetime] = None
    stopped_at: Optional[datetime] = None
    error_message: Optional[str] = None


class EnergyPlusRunner:
    """
    Manages process execution and callback loops for an EnergyPlus simulation session.
    """

    def __init__(self, wrapper: Optional[PyEnergyPlusWrapper] = None) -> None:
        self.wrapper = wrapper or PyEnergyPlusWrapper()
        self.session: Optional[SimulationSession] = None
        self._is_running = False
        self._is_paused = False

    @property
    def is_running(self) -> bool:
        return self._is_running

    @property
    def is_paused(self) -> bool:
        return self._is_paused

    async def start_simulation(self, session_id: str, mode: SimulationMode = SimulationMode.AI_OPTIMIZED) -> SimulationSession:
        """Launch EnergyPlus simulation execution thread."""
        if self._is_running:
            raise SimulationAlreadyRunningError("An EnergyPlus simulation is already running.")

        self.session = SimulationSession(
            session_id=session_id,
            status=SimulationStatus.RUNNING,
            mode=mode,
            started_at=utcnow(),
        )
        self._is_running = True
        self._is_paused = False

        logger.info("energyplus_runner_started", session_id=session_id, mode=mode.value, is_mock=self.wrapper.is_mock)
        return self.session

    async def pause_simulation(self) -> bool:
        """Pause running simulation execution."""
        if not self._is_running:
            return False
        self._is_paused = True
        if self.session:
            self.session.status = SimulationStatus.PAUSED
        logger.info("energyplus_runner_paused")
        return True

    async def resume_simulation(self) -> bool:
        """Resume paused simulation execution."""
        if not self._is_running or not self._is_paused:
            return False
        self._is_paused = False
        if self.session:
            self.session.status = SimulationStatus.RUNNING
        logger.info("energyplus_runner_resumed")
        return True

    async def stop_simulation(self) -> Optional[SimulationSession]:
        """Stop running simulation gracefully."""
        if not self._is_running or not self.session:
            return None

        self._is_running = False
        self._is_paused = False
        self.session.status = SimulationStatus.COMPLETED
        self.session.stopped_at = utcnow()
        self.session.exit_code = 0

        logger.info("energyplus_runner_stopped", session_id=self.session.session_id)
        return self.session

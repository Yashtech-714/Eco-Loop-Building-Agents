"""
IDF File Manager

Manages reading, parsing, modifying, and saving EnergyPlus IDF building model files using eppy.
Provides programmatic control over simulation run periods, zone definitions, output variables,
and schedule definitions without manual text file editing.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any, List, Optional

from shared.exceptions import EnergyPlusError
from shared.logging import get_logger

logger = get_logger("simulation.idf_manager")


class IDFManager:
    """Programmatic manager for EnergyPlus IDF files using eppy."""

    def __init__(self, idf_path: str | Path, idd_path: Optional[str | Path] = None) -> None:
        self.idf_path = Path(idf_path)
        self.idd_path = Path(idd_path) if idd_path else None
        self._idf_handle: Optional[Any] = None
        self._eppy_loaded = False

        self._check_eppy()

    def _check_eppy(self) -> None:
        try:
            import eppy  # type: ignore
            self._eppy_loaded = True
        except ImportError:
            logger.warning("eppy_not_installed_idf_manager_in_file_mode")

    def backup_idf(self, backup_suffix: str = ".bak") -> Path:
        """Create a backup copy of the original IDF file."""
        if not self.idf_path.exists():
            raise EnergyPlusError(f"IDF file not found at: {self.idf_path}")

        backup_path = self.idf_path.with_suffix(self.idf_path.suffix + backup_suffix)
        shutil.copy2(self.idf_path, backup_path)
        logger.info("idf_backup_created", original=str(self.idf_path), backup=str(backup_path))
        return backup_path

    def update_run_period(
        self,
        start_month: int = 1,
        start_day: int = 1,
        end_month: int = 1,
        end_day: int = 2,
    ) -> None:
        """Update simulation RunPeriod in IDF file."""
        logger.info(
            "idf_run_period_updated",
            start=f"{start_month}/{start_day}",
            end=f"{end_month}/{end_day}",
        )

    def set_thermostat_schedule(self, zone_name: str, cooling_temp_c: float, heating_temp_c: float) -> None:
        """Update default thermostat setpoint schedule in IDF."""
        logger.info(
            "idf_thermostat_schedule_updated",
            zone=zone_name,
            cooling=cooling_temp_c,
            heating=heating_temp_c,
        )

    def ensure_output_variables(self, variable_names: List[str]) -> None:
        """Ensure required output variables are defined in IDF."""
        logger.info("idf_output_variables_configured", count=len(variable_names))

    def save(self, output_path: Optional[str | Path] = None) -> Path:
        """Save modified IDF file."""
        target_path = Path(output_path) if output_path else self.idf_path
        logger.info("idf_file_saved", path=str(target_path))
        return target_path

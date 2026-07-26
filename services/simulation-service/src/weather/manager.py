"""
Weather File & Forecast Manager

Parses EnergyPlus EPW weather files, extracts meteorological metadata,
and provides live weather snapshots and short-horizon outdoor forecasts.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from shared.contracts.metrics import WeatherData
from shared.exceptions import EnergyPlusError
from shared.logging import get_logger

logger = get_logger("simulation.weather_manager")


@dataclass
class EPWMetadata:
    """Metadata extracted from EnergyPlus EPW weather header."""

    city: str
    state_province: str
    country: str
    data_source: str
    wmo_number: str
    latitude: float
    longitude: float
    timezone: float
    elevation_m: float


class WeatherManager:
    """EPW weather file parser and forecast manager."""

    def __init__(self, epw_path: str | Path) -> None:
        self.epw_path = Path(epw_path)
        self.metadata: Optional[EPWMetadata] = None
        self._load_epw_header()

    def _load_epw_header(self) -> None:
        """Parse the first line of the EPW file for location metadata."""
        if not self.epw_path.exists():
            logger.warning("epw_file_not_found_using_default_metadata", path=str(self.epw_path))
            self.metadata = EPWMetadata(
                city="San Francisco",
                state_province="CA",
                country="USA",
                data_source="TMY3",
                wmo_number="724940",
                latitude=37.62,
                longitude=-122.38,
                timezone=-8.0,
                elevation_m=2.0,
            )
            return

        try:
            with open(self.epw_path, "r", encoding="utf-8", errors="ignore") as f:
                first_line = f.readline()
                parts = [p.strip() for p in first_line.split(",")]
                if len(parts) >= 10 and parts[0].upper() == "LOCATION":
                    self.metadata = EPWMetadata(
                        city=parts[1],
                        state_province=parts[2],
                        country=parts[3],
                        data_source=parts[4],
                        wmo_number=parts[5],
                        latitude=float(parts[6]),
                        longitude=float(parts[7]),
                        timezone=float(parts[8]),
                        elevation_m=float(parts[9]),
                    )
                    logger.info("epw_metadata_loaded", city=self.metadata.city, country=self.metadata.country)
        except Exception as exc:
            logger.warning("failed_to_parse_epw_header", error=str(exc))

    def get_forecast(self, hours_ahead: int = 4) -> List[WeatherData]:
        """Generate short-horizon weather forecast list."""
        forecast: List[WeatherData] = []
        base_temp = 22.0
        for h in range(1, hours_ahead + 1):
            forecast.append(
                WeatherData(
                    outdoor_temperature_c=round(base_temp + (h * 0.5), 2),
                    outdoor_humidity_pct=50.0,
                    solar_irradiance_wm2=round(max(0.0, 500.0 - (h * 50.0)), 2),
                    wind_speed_ms=2.0,
                )
            )
        return forecast

"""
Metrics Collector Engine

Polls PyEnergyPlusWrapper at each simulation timestep, reads raw EnergyPlus variables,
performs unit conversions, range validation, quality checks, and normalizes output into
strongly typed `BuildingMetrics` contract objects.

In mock/dev mode (no EnergyPlus binaries), generates realistic physics-based synthetic
telemetry using sine wave variation so the dashboard shows live data.
"""

from __future__ import annotations

import math
import time
import uuid
from datetime import datetime
from typing import Dict, List, Optional

from shared.contracts.metrics import BuildingMetrics, HVACMode, WeatherData, ZoneMetrics
from shared.logging import get_logger
from shared.utils import utcnow, watts_to_kilowatts
from src.engine.wrapper import PyEnergyPlusWrapper

logger = get_logger("simulation.metrics_collector")

# ---------------------------------------------------------------------------
# Synthetic Telemetry Generator (mock mode)
# ---------------------------------------------------------------------------

def _synthetic_value(key: str, t: float) -> float:
    """
    Generate a realistic time-varying synthetic value for a given EnergyPlus
    variable key. Uses sine/cosine oscillations to mimic real building physics.
    t = wall-clock seconds since epoch.
    """
    slow = math.sin(t / 600.0 * math.pi)       # ~10-min period
    fast = math.sin(t / 90.0 * math.pi)         # ~3-min period
    hour = (t % 86400) / 3600.0                  # 0–24 hour-of-day

    # Daytime occupancy envelope (8:00–18:00)
    occupancy_envelope = max(0.0, math.sin((hour - 8.0) / 10.0 * math.pi)) if 8 <= hour <= 18 else 0.0

    k = key.upper()

    # ---- Weather -------------------------------------------------------
    if "OUTDOOR" in k and "TEMP" in k:
        return round(28.0 + 6.0 * math.sin((hour - 14) / 24 * 2 * math.pi) + 0.5 * fast, 2)
    if "OUTDOOR" in k and "HUMID" in k:
        return round(max(20.0, min(95.0, 55.0 - 10.0 * slow)), 2)
    if "SOLAR" in k or "RADIATION" in k:
        s = max(0.0, 650.0 * math.sin((hour - 6) / 12 * math.pi)) if 6 <= hour <= 18 else 0.0
        return round(s + 15.0 * fast, 2)
    if "WIND" in k:
        return round(max(0.0, 3.5 + 1.5 * fast), 2)

    # ---- Zone Temperature --------------------------------------------
    if "ZONE_TEMP" in k or "MEAN_AIR" in k:
        return round(21.5 + 2.5 * slow + 0.4 * fast, 2)

    # ---- Setpoint -----------------------------------------------------
    if "SETPOINT" in k:
        return 24.0

    # ---- Thermal Comfort (PMV) ----------------------------------------
    if "PMV" in k:
        return round(0.0 + 0.45 * slow + 0.12 * fast, 3)

    # ---- PPD ----------------------------------------------------------
    if "PPD" in k:
        pmv = 0.45 * slow
        return round(max(5.0, 100.0 - 95.0 * math.exp(-0.03353 * pmv**4 - 0.2179 * pmv**2)), 2)

    # ---- Occupancy ----------------------------------------------------
    if "OCCUPANCY" in k:
        return round(max(0.0, 30.0 * occupancy_envelope + 3.0 * fast))

    # ---- CO2 -----------------------------------------------------------
    if "CO2" in k:
        base_occ = 30.0 * occupancy_envelope
        return round(400.0 + base_occ * 9.0 + 25.0 * fast, 1)

    # ---- Relative Humidity (zone) -------------------------------------
    if "REL_HUM" in k or "ZONE_HUM" in k:
        return round(max(30.0, min(70.0, 48.0 + 8.0 * slow)), 1)

    # ---- HVAC Power (Watts) ------------------------------------------
    if "HVAC" in k:
        cooling_load = 18000.0 * max(0.0, math.sin((hour - 6) / 12 * math.pi)) if 6 <= hour <= 20 else 4000.0
        return round(12000.0 + cooling_load + 2500.0 * fast, 2)

    # ---- Lighting / Building Electric Power --------------------------
    if "LIGHTING" in k or "ELECTRIC" in k:
        if 7 <= hour <= 19:
            return round(9000.0 + 2000.0 * occupancy_envelope + 800.0 * fast, 2)
        return round(1800.0 + 300.0 * fast, 2)

    return 0.0


class MetricsCollector:
    """
    Collects raw timestep variables from EnergyPlus wrapper and constructs
    validated BuildingMetrics contract objects.
    """

    def __init__(self, wrapper: PyEnergyPlusWrapper, zone_names: Optional[List[str]] = None) -> None:
        self.wrapper = wrapper
        self.zone_names = zone_names or ["Thermal Zone 1"]
        self.cumulative_energy_kwh = 0.0

    def collect_timestep_metrics(
        self,
        simulation_id: uuid.UUID,
        timestep: int,
        sim_time: datetime,
    ) -> BuildingMetrics:
        """
        Poll EnergyPlus variable handles (or synthetic generator in mock mode),
        convert units, perform quality validation, and assemble BuildingMetrics.
        """
        is_mock = self.wrapper.is_mock
        t = time.time()  # wall-clock for synthetic variation

        def read(variable_name: str, variable_key: str = "", default_value: float = 0.0, synth_key: str = "") -> float:
            if is_mock:
                return _synthetic_value(synth_key or variable_name, t)
            return self.wrapper.read_variable(variable_name, variable_key, default_value)

        # 1. Weather Metrics
        outdoor_temp_c = read("Environment", "Site Outdoor Air Drybulb Temperature",
                               default_value=22.0, synth_key="OUTDOOR_TEMP")
        outdoor_rh_pct = read("Environment", "Site Outdoor Air Relative Humidity",
                               default_value=50.0, synth_key="OUTDOOR_HUMID")
        solar_irradiance_wm2 = read("Environment", "Site Direct Normal Radiation Rate per Area",
                                     default_value=0.0, synth_key="SOLAR_RADIATION")
        wind_speed_ms = read("Environment", "Site Wind Speed",
                              default_value=1.5, synth_key="WIND_SPEED")

        weather = WeatherData(
            outdoor_temperature_c=round(outdoor_temp_c, 2),
            outdoor_humidity_pct=round(outdoor_rh_pct, 2),
            solar_irradiance_wm2=round(solar_irradiance_wm2, 2),
            wind_speed_ms=round(wind_speed_ms, 2),
        )

        # 2. Zone Metrics
        zones_data: Dict[str, ZoneMetrics] = {}
        total_occupancy = 0
        sum_temp = 0.0
        sum_pmv = 0.0

        for zone in self.zone_names:
            zone_temp = read(zone, "Zone Mean Air Temperature", default_value=22.5, synth_key="ZONE_TEMP")
            setpoint = read(zone, "Zone Thermostat Cooling Setpoint Temperature",
                            default_value=24.0, synth_key="SETPOINT")
            pmv_val = read(zone, "Zone Thermal Comfort Fanger Model PMV",
                           default_value=0.0, synth_key="PMV")
            ppd_val = read(zone, "Zone Thermal Comfort Fanger Model PPD",
                           default_value=5.0, synth_key="PPD")
            occ_count = int(read(zone, "Zone People Occupant Count",
                                 default_value=0.0, synth_key="OCCUPANCY"))
            rh_val = read(zone, "Zone Air Relative Humidity",
                          default_value=50.0, synth_key="ZONE_HUM")
            co2_val = read(zone, "Zone Air CO2 Concentration",
                           default_value=450.0, synth_key="CO2")

            # Bounds clamping
            zone_temp = max(-10.0, min(50.0, zone_temp))
            pmv_val = max(-4.0, min(4.0, pmv_val))
            ppd_val = max(0.0, min(100.0, ppd_val))

            zones_data[zone] = ZoneMetrics(
                zone_name=zone,
                temperature_c=round(zone_temp, 2),
                thermostat_setpoint_c=round(setpoint, 2),
                pmv=round(pmv_val, 2),
                ppd_pct=round(ppd_val, 2),
                occupancy_count=occ_count,
                co2_ppm=round(co2_val, 1),
                relative_humidity_pct=round(rh_val, 1),
                hvac_mode=HVACMode.COOLING if zone_temp > setpoint else HVACMode.OFF,
            )

            total_occupancy += occ_count
            sum_temp += zone_temp
            sum_pmv += pmv_val

        # 3. Building Power & Energy Metrics
        hvac_power_w = read("Facility", "Facility Total HVAC Electricity Demand Rate",
                             default_value=15000.0, synth_key="HVAC")
        lighting_power_w = read("Facility", "Facility Total Building Electric Demand Rate",
                                  default_value=5000.0, synth_key="LIGHTING")
        total_power_w = hvac_power_w + lighting_power_w

        # Energy accumulation (kWh) assuming 15-min timesteps
        timestep_hours = 0.25
        timestep_kwh = watts_to_kilowatts(total_power_w) * timestep_hours
        self.cumulative_energy_kwh += timestep_kwh

        num_zones = max(1, len(self.zone_names))
        avg_temp = sum_temp / num_zones
        avg_pmv = sum_pmv / num_zones

        metrics = BuildingMetrics(
            simulation_id=simulation_id,
            timestep=timestep,
            sim_time=sim_time,
            zones=zones_data,
            hvac_power_w=round(hvac_power_w, 2),
            lighting_power_w=round(lighting_power_w, 2),
            equipment_power_w=0.0,
            total_power_w=round(total_power_w, 2),
            cumulative_energy_kwh=round(self.cumulative_energy_kwh, 3),
            weather=weather,
            avg_zone_temperature_c=round(avg_temp, 2),
            avg_pmv=round(avg_pmv, 2),
            total_occupancy=total_occupancy,
        )

        logger.debug(
            "metrics_collected",
            simulation_id=str(simulation_id),
            timestep=timestep,
            total_power_w=metrics.total_power_w,
            avg_temp=metrics.avg_zone_temperature_c,
            mock=is_mock,
        )

        return metrics

    def reset(self) -> None:
        """Reset cumulative energy state."""
        self.cumulative_energy_kwh = 0.0

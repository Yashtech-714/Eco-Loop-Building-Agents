"""Unit tests for WeatherManager."""

from src.weather.manager import WeatherManager


def test_weather_manager_fallback(tmp_path):
    """Verify WeatherManager provides fallback weather metadata and forecast when EPW file is missing."""
    epw_file = tmp_path / "missing.epw"
    manager = WeatherManager(epw_path=epw_file)

    assert manager.metadata is not None
    assert manager.metadata.city == "San Francisco"

    forecast = manager.get_forecast(hours_ahead=4)
    assert len(forecast) == 4
    assert forecast[0].outdoor_temperature_c == 22.5

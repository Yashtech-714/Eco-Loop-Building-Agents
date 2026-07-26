"""
YAML Configuration Loader

Utility for loading and parsing YAML configuration files into typed Pydantic models
with environment-specific overrides (development, testing, production).
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, TypeVar

import yaml
from pydantic import BaseModel

from shared.exceptions import ConfigurationException

T = TypeVar("T", bound=BaseModel)


def load_yaml_config(file_path: str | Path, model_cls: type[T]) -> T:
    """
    Load YAML file and parse into Pydantic model.

    Args:
        file_path: Path to the YAML file.
        model_cls: Pydantic model class to validate against.

    Returns:
        Instance of model_cls populated with validated YAML data.
    """
    path = Path(file_path)
    if not path.exists():
        raise ConfigurationException(f"Configuration file not found at: {path}")

    try:
        with open(path, "r", encoding="utf-8") as f:
            raw_data = yaml.safe_load(f) or {}
    except Exception as exc:
        raise ConfigurationException(
            f"Failed to parse YAML configuration at {path}: {exc}"
        ) from exc

    try:
        return model_cls.model_validate(raw_data)
    except Exception as exc:
        raise ConfigurationException(
            f"YAML configuration validation failed for {model_cls.__name__}: {exc}"
        ) from exc


def load_env_overridden_yaml(
    base_file_path: str | Path,
    model_cls: type[T],
    env: str | None = None,
) -> T:
    """
    Load base YAML configuration and overlay environment-specific file if present.
    Example: agent.yaml + agent.production.yaml

    Args:
        base_file_path: Path to base YAML file.
        model_cls: Pydantic model class to validate against.
        env: Environment name (development, testing, production). Defaults to ENVIRONMENT env var.

    Returns:
        Instance of model_cls with merged configuration.
    """
    current_env = env or os.getenv("ENVIRONMENT", "development")
    base_path = Path(base_file_path)

    base_data = {}
    if base_path.exists():
        with open(base_path, "r", encoding="utf-8") as f:
            base_data = yaml.safe_load(f) or {}

    env_path = base_path.parent / f"{base_path.stem}.{current_env}{base_path.suffix}"
    if env_path.exists():
        with open(env_path, "r", encoding="utf-8") as f:
            env_data = yaml.safe_load(f) or {}
            base_data.update(env_data)

    return model_cls.model_validate(base_data)

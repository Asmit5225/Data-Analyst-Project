"""
Configuration loader — reads settings.yaml and exposes a typed Settings object.
"""
from __future__ import annotations

import logging
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field

CONFIG_PATH = Path(__file__).parent.parent.parent / "config" / "settings.yaml"


# ---------------------------------------------------------------------------
# Pydantic models for type-safe config access
# ---------------------------------------------------------------------------

class AppConfig(BaseModel):
    name: str
    version: str
    description: str
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000


class DataConfig(BaseModel):
    source_path: str
    date_column: str
    date_format: str
    cache_ttl_seconds: int = 300


class KPIThresholds(BaseModel):
    high: float
    medium: float
    low: float


class KPIConfig(BaseModel):
    gross_margin_thresholds: KPIThresholds
    margin_risk_threshold: float
    pareto_target: float


class FactoryInfo(BaseModel):
    name: str
    latitude: float
    longitude: float


class CORSConfig(BaseModel):
    origins: list[str]
    allow_credentials: bool = True
    allow_methods: list[str] = ["GET", "POST", "OPTIONS"]
    allow_headers: list[str] = ["*"]


class LoggingConfig(BaseModel):
    level: str = "INFO"
    format: str = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


class Settings(BaseModel):
    app: AppConfig
    data: DataConfig
    kpis: KPIConfig
    factories: list[FactoryInfo]
    product_factory_map: dict[str, str]
    cors: CORSConfig
    logging: LoggingConfig


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load and cache settings from YAML config."""
    raw: dict[str, Any] = yaml.safe_load(CONFIG_PATH.read_text())
    settings = Settings(**raw)

    # Configure root logger once
    logging.basicConfig(
        level=getattr(logging, settings.logging.level),
        format=settings.logging.format,
    )
    return settings

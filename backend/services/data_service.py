"""
DataService — loads the CSV once, caches the DataFrame, and exposes
filtered/aggregated views used by every KPI endpoint.
"""
from __future__ import annotations

import logging
from functools import lru_cache
from pathlib import Path
from typing import Optional

import pandas as pd

from backend.core.config import get_settings

logger = logging.getLogger(__name__)


class DataService:
    """Singleton-style data service; call get_data_service() instead of constructing."""

    def __init__(self) -> None:
        settings = get_settings()
        csv_path = Path(settings.data.source_path)
        logger.info("Loading dataset from %s", csv_path)
        self._df: pd.DataFrame = pd.read_csv(csv_path, parse_dates=[settings.data.date_column])

        # Attach factory information
        pfm = settings.product_factory_map
        self._df["Factory"] = self._df["Product Name"].map(pfm).fillna("Unknown")

        # Normalise column names (strip surrounding whitespace)
        self._df.columns = self._df.columns.str.strip()

        logger.info("Dataset loaded: %d rows, %d columns", *self._df.shape)

    # ------------------------------------------------------------------
    # Public helpers
    # ------------------------------------------------------------------

    def get_df(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        divisions: Optional[list[str]] = None,
        products: Optional[list[str]] = None,
        min_margin: Optional[float] = None,
        max_margin: Optional[float] = None,
    ) -> pd.DataFrame:
        """Return a filtered copy of the dataset."""
        df = self._df.copy()

        if start_date:
            df = df[df["Order Date"] >= pd.Timestamp(start_date)]
        if end_date:
            df = df[df["Order Date"] <= pd.Timestamp(end_date)]
        if divisions:
            df = df[df["Division"].isin(divisions)]
        if products:
            df = df[df["Product Name"].isin(products)]
        if min_margin is not None:
            df = df[df["Gross Margin (%)"] >= min_margin]
        if max_margin is not None:
            df = df[df["Gross Margin (%)"] <= max_margin]

        return df

    def get_date_range(self) -> dict[str, str]:
        col = self._df["Order Date"]
        return {
            "min": col.min().strftime("%Y-%m-%d"),
            "max": col.max().strftime("%Y-%m-%d"),
        }

    def get_divisions(self) -> list[str]:
        return sorted(self._df["Division"].dropna().unique().tolist())

    def get_products(self) -> list[str]:
        return sorted(self._df["Product Name"].dropna().unique().tolist())


@lru_cache(maxsize=1)
def get_data_service() -> DataService:
    return DataService()

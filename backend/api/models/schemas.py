"""
Shared Pydantic models for request parameters and API responses.
"""
from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel, Field


class FilterParams(BaseModel):
    """Common filter parameters applied across all KPI endpoints."""
    start_date: Optional[str] = Field(None, example="2024-01-01")
    end_date: Optional[str] = Field(None, example="2025-12-31")
    divisions: Optional[list[str]] = Field(None, example=["Chocolate", "Sugar"])
    products: Optional[list[str]] = Field(None)
    min_margin: Optional[float] = Field(None, ge=0, le=100)
    max_margin: Optional[float] = Field(None, ge=0, le=100)


class APIResponse(BaseModel):
    """Standard API envelope."""
    success: bool = True
    data: Any
    meta: Optional[dict[str, Any]] = None
    error: Optional[str] = None

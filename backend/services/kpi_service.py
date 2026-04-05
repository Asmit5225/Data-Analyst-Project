"""
KPIService — pure computation functions that accept a filtered DataFrame
and return structured dicts consumed by the API routes.
"""
from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd

from backend.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _safe_divide(num: float, den: float, default: float = 0.0) -> float:
    return round(num / den, 4) if den else default


def _round2(val) -> float:
    return round(float(val), 2)


# ---------------------------------------------------------------------------
# KPI 1 — Summary / Overview
# ---------------------------------------------------------------------------


def compute_overview(df: pd.DataFrame) -> dict[str, Any]:
    total_sales = df["Sales"].sum()
    print("arindam da")
    total_profit = df["Gross Profit"].sum()
    total_cost = df["Cost"].sum()
    total_units = df["Units"].sum()
    overall_margin = _safe_divide(total_profit, total_sales) * 100
    avg_profit_per_unit = _safe_divide(total_profit, total_units)

    thresholds = settings.kpis.gross_margin_thresholds
    margin_flag = (
        "High" if overall_margin >= thresholds.high
        else "Medium" if overall_margin >= thresholds.medium
        else "Low"
    )

    return {
        "total_sales": _round2(total_sales),
        "total_gross_profit": _round2(total_profit),
        "total_cost": _round2(total_cost),
        "total_units": int(total_units),
        "overall_gross_margin_pct": _round2(overall_margin),
        "avg_profit_per_unit": _round2(avg_profit_per_unit),
        "margin_health": margin_flag,
        "record_count": int(len(df)),
    }


# ---------------------------------------------------------------------------
# KPI 2 — Product-Level Profitability
# ---------------------------------------------------------------------------

def compute_product_profitability(df: pd.DataFrame) -> list[dict[str, Any]]:
    grp = (
        df.groupby(["Product Name", "Division", "Factory"])
        .agg(
            total_sales=("Sales", "sum"),
            total_profit=("Gross Profit", "sum"),
            total_cost=("Cost", "sum"),
            total_units=("Units", "sum"),
            order_count=("Order ID", "nunique"),
        )
        .reset_index()
    )
    total_sales_all = grp["total_sales"].sum()
    total_profit_all = grp["total_profit"].sum()

    grp["gross_margin_pct"] = (grp["total_profit"] / grp["total_sales"] * 100).round(2)
    grp["profit_per_unit"] = (grp["total_profit"] / grp["total_units"]).round(2)
    grp["revenue_per_unit"] = (grp["total_sales"] / grp["total_units"]).round(2)
    grp["cost_per_unit"] = (grp["total_cost"] / grp["total_units"]).round(2)
    grp["revenue_contribution_pct"] = (grp["total_sales"] / total_sales_all * 100).round(2)
    grp["profit_contribution_pct"] = (grp["total_profit"] / total_profit_all * 100).round(2)

    risk_threshold = settings.kpis.margin_risk_threshold
    grp["margin_risk"] = grp["gross_margin_pct"] < risk_threshold

    grp = grp.sort_values("total_profit", ascending=False)

    return grp.round(2).to_dict(orient="records")


# ---------------------------------------------------------------------------
# KPI 3 — Division Performance
# ---------------------------------------------------------------------------

def compute_division_performance(df: pd.DataFrame) -> list[dict[str, Any]]:
    grp = (
        df.groupby("Division")
        .agg(
            total_sales=("Sales", "sum"),
            total_profit=("Gross Profit", "sum"),
            total_cost=("Cost", "sum"),
            total_units=("Units", "sum"),
            product_count=("Product Name", "nunique"),
            order_count=("Order ID", "nunique"),
        )
        .reset_index()
    )
    total_sales_all = grp["total_sales"].sum()
    total_profit_all = grp["total_profit"].sum()

    grp["gross_margin_pct"] = (grp["total_profit"] / grp["total_sales"] * 100).round(2)
    grp["profit_per_unit"] = (grp["total_profit"] / grp["total_units"]).round(2)
    grp["revenue_share_pct"] = (grp["total_sales"] / total_sales_all * 100).round(2)
    grp["profit_share_pct"] = (grp["total_profit"] / total_profit_all * 100).round(2)
    grp["revenue_profit_ratio"] = (grp["total_sales"] / grp["total_profit"]).round(2)

    return grp.round(2).sort_values("total_profit", ascending=False).to_dict(orient="records")


# ---------------------------------------------------------------------------
# KPI 4 — Pareto / Profit Concentration
# ---------------------------------------------------------------------------

def compute_pareto(df: pd.DataFrame) -> dict[str, Any]:
    target = settings.kpis.pareto_target / 100.0

    # --- By Product ---
    prod = (
        df.groupby("Product Name")
        .agg(total_sales=("Sales", "sum"), total_profit=("Gross Profit", "sum"))
        .sort_values("total_profit", ascending=False)
        .reset_index()
    )
    prod["cum_profit_pct"] = prod["total_profit"].cumsum() / prod["total_profit"].sum() * 100
    prod["cum_sales_pct"] = prod["total_sales"].cumsum() / prod["total_sales"].sum() * 100

    n_products_80_profit = int((prod["cum_profit_pct"] <= settings.kpis.pareto_target).sum()) + 1
    n_products_80_revenue = int((prod["cum_sales_pct"] <= settings.kpis.pareto_target).sum()) + 1

    prod_records = prod.round(2).to_dict(orient="records")

    # --- By Region ---
    region = (
        df.groupby("Region")
        .agg(total_sales=("Sales", "sum"), total_profit=("Gross Profit", "sum"))
        .sort_values("total_profit", ascending=False)
        .reset_index()
    )
    region["cum_profit_pct"] = region["total_profit"].cumsum() / region["total_profit"].sum() * 100
    region_records = region.round(2).to_dict(orient="records")

    return {
        "pareto_target_pct": settings.kpis.pareto_target,
        "n_products_for_80pct_profit": n_products_80_profit,
        "n_products_for_80pct_revenue": n_products_80_revenue,
        "total_products": len(prod),
        "product_pareto": prod_records,
        "region_profit_ranking": region_records,
    }


# ---------------------------------------------------------------------------
# KPI 5 — Cost vs Margin Diagnostics
# ---------------------------------------------------------------------------

def compute_cost_diagnostics(df: pd.DataFrame) -> dict[str, Any]:
    risk_threshold = settings.kpis.margin_risk_threshold

    prod = (
        df.groupby(["Product Name", "Division"])
        .agg(
            total_sales=("Sales", "sum"),
            total_profit=("Gross Profit", "sum"),
            total_cost=("Cost", "sum"),
            total_units=("Units", "sum"),
        )
        .reset_index()
    )
    prod["gross_margin_pct"] = (prod["total_profit"] / prod["total_sales"] * 100).round(2)
    prod["cost_ratio_pct"] = (prod["total_cost"] / prod["total_sales"] * 100).round(2)

    risk_flags = []
    for _, row in prod.iterrows():
        flags = []
        if row["gross_margin_pct"] < risk_threshold:
            flags.append("low_margin")
        if row["cost_ratio_pct"] > (100 - risk_threshold):
            flags.append("high_cost_ratio")
        risk_flags.append({
            "product": row["Product Name"],
            "division": row["Division"],
            "gross_margin_pct": row["gross_margin_pct"],
            "cost_ratio_pct": row["cost_ratio_pct"],
            "total_sales": _round2(row["total_sales"]),
            "total_cost": _round2(row["total_cost"]),
            "risk_flags": flags,
            "at_risk": len(flags) > 0,
        })

    scatter_data = prod[[
        "Product Name", "Division", "total_sales", "total_cost",
        "gross_margin_pct", "total_units"
    ]].round(2).to_dict(orient="records")

    return {
        "risk_threshold_pct": risk_threshold,
        "products_at_risk": sum(1 for r in risk_flags if r["at_risk"]),
        "total_products": len(risk_flags),
        "risk_details": sorted(risk_flags, key=lambda x: x["gross_margin_pct"]),
        "scatter_data": scatter_data,
    }


# ---------------------------------------------------------------------------
# KPI 6 — Time-Series / Trend
# ---------------------------------------------------------------------------

def compute_trend(df: pd.DataFrame) -> dict[str, Any]:
    monthly = (
        df.groupby(["Year", "Month", "Month Name", "Quarter"])
        .agg(
            total_sales=("Sales", "sum"),
            total_profit=("Gross Profit", "sum"),
            total_units=("Units", "sum"),
            order_count=("Order ID", "nunique"),
        )
        .reset_index()
        .sort_values(["Year", "Month"])
    )
    monthly["gross_margin_pct"] = (monthly["total_profit"] / monthly["total_sales"] * 100).round(2)
    monthly["period"] = monthly["Year"].astype(str) + "-" + monthly["Month"].astype(str).str.zfill(2)

    quarterly = (
        df.groupby(["Year", "Quarter"])
        .agg(
            total_sales=("Sales", "sum"),
            total_profit=("Gross Profit", "sum"),
            total_units=("Units", "sum"),
        )
        .reset_index()
        .sort_values(["Year", "Quarter"])
    )
    quarterly["gross_margin_pct"] = (quarterly["total_profit"] / quarterly["total_sales"] * 100).round(2)

    division_trend = (
        df.groupby(["Year", "Month", "Division"])
        .agg(total_profit=("Gross Profit", "sum"), total_sales=("Sales", "sum"))
        .reset_index()
        .sort_values(["Year", "Month"])
    )
    division_trend["gross_margin_pct"] = (division_trend["total_profit"] / division_trend["total_sales"] * 100).round(2)
    division_trend["period"] = division_trend["Year"].astype(str) + "-" + division_trend["Month"].astype(str).str.zfill(2)

    return {
        "monthly": monthly.round(2).to_dict(orient="records"),
        "quarterly": quarterly.round(2).to_dict(orient="records"),
        "division_monthly": division_trend.round(2).to_dict(orient="records"),
    }


# ---------------------------------------------------------------------------
# KPI 7 — Margin Volatility
# ---------------------------------------------------------------------------

def compute_margin_volatility(df: pd.DataFrame) -> list[dict[str, Any]]:
    monthly_prod = (
        df.groupby(["Product Name", "Year", "Month"])
        .agg(
            sales=("Sales", "sum"),
            profit=("Gross Profit", "sum"),
        )
        .reset_index()
    )
    monthly_prod["margin"] = monthly_prod["profit"] / monthly_prod["sales"] * 100

    vol = (
        monthly_prod.groupby("Product Name")
        .agg(
            avg_margin=("margin", "mean"),
            std_margin=("margin", "std"),
            min_margin=("margin", "min"),
            max_margin=("margin", "max"),
            data_points=("margin", "count"),
        )
        .reset_index()
    )
    vol["margin_range"] = vol["max_margin"] - vol["min_margin"]
    vol["volatility_label"] = pd.cut(
        vol["std_margin"].fillna(0),
        bins=[-1, 2, 5, 999],
        labels=["Stable", "Moderate", "Volatile"],
    ).astype(str)

    return vol.round(2).sort_values("std_margin", ascending=False).to_dict(orient="records")

"""
/api/kpi/trend  — monthly/quarterly time-series.
/api/kpi/volatility — margin volatility by product.
"""
from fastapi import APIRouter
from backend.api.models.schemas import FilterParams, APIResponse
from backend.services.data_service import get_data_service
from backend.services.kpi_service import compute_trend, compute_margin_volatility

trend_router = APIRouter(prefix="/trend", tags=["KPI - Trend"])
volatility_router = APIRouter(prefix="/volatility", tags=["KPI - Volatility"])


@trend_router.post("/", response_model=APIResponse, summary="Time-series trend")
def get_trend(filters: FilterParams = FilterParams()):
    df = get_data_service().get_df(**filters.model_dump())
    return APIResponse(data=compute_trend(df), meta={"filtered_records": len(df)})


@volatility_router.post("/", response_model=APIResponse, summary="Margin volatility")
def get_volatility(filters: FilterParams = FilterParams()):
    df = get_data_service().get_df(**filters.model_dump())
    return APIResponse(data=compute_margin_volatility(df), meta={"filtered_records": len(df)})

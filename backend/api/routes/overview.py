"""
/api/kpi/overview — high-level summary KPIs.
"""
from fastapi import APIRouter, Depends
from backend.api.models.schemas import FilterParams, APIResponse
from backend.services.data_service import get_data_service
from backend.services.kpi_service import compute_overview

router = APIRouter(prefix="/overview", tags=["KPI - Overview"])


@router.post("/", response_model=APIResponse, summary="Summary KPIs")
def get_overview(filters: FilterParams = FilterParams()):
    df = get_data_service().get_df(**filters.model_dump())
    return APIResponse(
        data=compute_overview(df),
        meta={"filtered_records": len(df)},
    )

"""
/api/kpi/divisions — division-level performance aggregation.
"""
from fastapi import APIRouter
from backend.api.models.schemas import FilterParams, APIResponse
from backend.services.data_service import get_data_service
from backend.services.kpi_service import compute_division_performance

router = APIRouter(prefix="/divisions", tags=["KPI - Divisions"])


@router.post("/", response_model=APIResponse, summary="Division performance")
def get_division_performance(filters: FilterParams = FilterParams()):
    df = get_data_service().get_df(**filters.model_dump())
    return APIResponse(
        data=compute_division_performance(df),
        meta={"filtered_records": len(df)},
    )

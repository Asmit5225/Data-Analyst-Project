"""
/api/kpi/cost-diagnostics — cost vs margin scatter + risk flags.
"""
from fastapi import APIRouter
from backend.api.models.schemas import FilterParams, APIResponse
from backend.services.data_service import get_data_service
from backend.services.kpi_service import compute_cost_diagnostics

router = APIRouter(prefix="/cost-diagnostics", tags=["KPI - Cost Diagnostics"])


@router.post("/", response_model=APIResponse, summary="Cost vs margin diagnostics")
def get_cost_diagnostics(filters: FilterParams = FilterParams()):
    df = get_data_service().get_df(**filters.model_dump())
    return APIResponse(
        data=compute_cost_diagnostics(df),
        meta={"filtered_records": len(df)},
    )

"""
/api/kpi/pareto — profit concentration / Pareto analysis.
"""
from fastapi import APIRouter
from backend.api.models.schemas import FilterParams, APIResponse
from backend.services.data_service import get_data_service
from backend.services.kpi_service import compute_pareto

router = APIRouter(prefix="/pareto", tags=["KPI - Pareto"])


@router.post("/", response_model=APIResponse, summary="Pareto / profit concentration")
def get_pareto(filters: FilterParams = FilterParams()):
    df = get_data_service().get_df(**filters.model_dump())
    return APIResponse(
        data=compute_pareto(df),
        meta={"filtered_records": len(df)},
    )

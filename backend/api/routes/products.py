"""
/api/kpi/products — product-level profitability leaderboard.
"""
from fastapi import APIRouter
from backend.api.models.schemas import FilterParams, APIResponse
from backend.services.data_service import get_data_service
from backend.services.kpi_service import compute_product_profitability

router = APIRouter(prefix="/products", tags=["KPI - Products"])


@router.post("/", response_model=APIResponse, summary="Product-level profitability")
def get_product_profitability(filters: FilterParams = FilterParams()):
    df = get_data_service().get_df(**filters.model_dump())
    return APIResponse(
        data=compute_product_profitability(df),
        meta={"filtered_records": len(df)},
    )

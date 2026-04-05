"""
/api/meta — dataset metadata: date range, dimension values, etc.
"""
from fastapi import APIRouter
from backend.api.models.schemas import APIResponse
from backend.services.data_service import get_data_service

router = APIRouter(prefix="/meta", tags=["Meta"])


@router.get("/", response_model=APIResponse, summary="Dataset metadata")
def get_metadata():
    """Return available filter values (date range, divisions, products)."""
    svc = get_data_service()
    return APIResponse(data={
        "date_range": svc.get_date_range(),
        "divisions": svc.get_divisions(),
        "products": svc.get_products(),
    })

"""AI description generation route."""
from fastapi import APIRouter, Depends
from app import schemas, auth, ai_service

router = APIRouter(prefix="/ai", tags=["AI"])


@router.post("/product-description", response_model=schemas.AIDescriptionResponse)
def generate_product_description(
    request: schemas.AIDescriptionRequest,
    current_user: schemas.UserResponse = Depends(auth.get_current_user),
):
    """Generate a professional two-sentence marketing description for a product."""
    return ai_service.generate_product_description(request)

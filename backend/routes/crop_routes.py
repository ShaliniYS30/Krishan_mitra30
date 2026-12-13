"""Crop recommendation API routes."""

from typing import Optional

from fastapi import APIRouter, Depends

from ..auth import get_current_user, get_optional_user
from ..models import CropRecommendationRequest, CropRecommendationResponse, UserPublic
from ..services.crop_service import get_crop_history, recommend_crop

router = APIRouter(prefix="/api/crops", tags=["Crop Recommendation"])


@router.post("/recommend", response_model=CropRecommendationResponse)
def create_crop_recommendation(
    payload: CropRecommendationRequest,
    current_user: Optional[UserPublic] = Depends(get_optional_user),
):
    """Recommend suitable crops from soil and weather inputs using the ML model."""
    user_id = current_user.id if current_user else None
    return recommend_crop(payload, user_id=user_id)


@router.get("/history")
def list_crop_history(current_user: UserPublic = Depends(get_current_user)):
    """Return past crop recommendations saved for the signed-in farmer."""
    return {"history": get_crop_history(current_user.id)}

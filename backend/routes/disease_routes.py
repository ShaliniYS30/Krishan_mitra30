"""Plant disease detection API routes."""

from typing import Optional

from fastapi import APIRouter, Depends, File, Form, UploadFile

from ..auth import get_current_user, get_optional_user
from ..models import UserPublic
from ..services.disease_service import analyze_leaf_image, get_disease_history

router = APIRouter(prefix="/api/disease", tags=["Plant Disease Detection"])


@router.post("/analyze")
async def upload_and_analyze_leaf(
    file: UploadFile = File(...),
    crop_name: str = Form(default=""),
    language: str = Form(default="en"),
    current_user: Optional[UserPublic] = Depends(get_optional_user),
):
    """Upload a crop/leaf image and run a trained disease model if installed."""
    user_id = current_user.id if current_user else None
    return await analyze_leaf_image(
        file=file, crop_name=crop_name, language=language, user_id=user_id
    )


@router.get("/history")
def list_disease_history(current_user: UserPublic = Depends(get_current_user)):
    """Return previous leaf uploads for the signed-in farmer."""
    return {"history": get_disease_history(current_user.id)}

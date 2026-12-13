"""Government agriculture schemes API routes."""

from typing import Optional

from fastapi import APIRouter, Query

from ..services.schemes_service import list_schemes

router = APIRouter(prefix="/api/schemes", tags=["Government Schemes"])


@router.get("")
def fetch_schemes(
    search: Optional[str] = Query(default=None, description="Search keyword"),
    category: Optional[str] = Query(default=None, description="Filter by scheme category"),
):
    """Return government agricultural schemes with eligibility, benefits, and official links."""
    return list_schemes(search=search, category=category)

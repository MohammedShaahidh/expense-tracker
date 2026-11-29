from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import services
from app.database import get_db
from app.schemas import MonthlySummaryResponse

router = APIRouter(prefix="/summary", tags=["Summary"])

@router.get("", response_model=MonthlySummaryResponse, summary="Get monthly summary", description="Retrieve a summary of expenses for a specific month, including total amount spent and breakdown by category.")
def get_monthly_summary(month: str = Query(default=None, description="Month in YYYY-MM format.", examples=["2026-03"]), db: Session = Depends(get_db)) -> MonthlySummaryResponse:
    """Get a summary of expenses for a specific month."""
    if month is None or not month.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Query parameter 'month' is required in YYYY-MM format.")

    try:
        summary_data = services.get_monthly_summary(db, month.strip())
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) 
    return MonthlySummaryResponse(**summary_data)
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app import services
from app.database import get_db
from app.schemas import ExpenseCreate, ExpenseResponse, ExpenseUpdate

router = APIRouter(prefix="/expenses", tags=["Expenses"])

@router.get("", response_model=list[ExpenseResponse], summary="List expenses", description="Retrieve a list of expenses, optionally filtered by category and/or date range.")
def list_expenses(
    category_id: int | None = Query(default=None, gt=0, description="Filter expenses by category ID."),
    from_date: date | None = Query(default=None, description="Filter expenses from this date (inclusive). Format: YYYY-MM-DD."),
    to_date: date | None = Query(default=None, description="Filter expenses up to this date (inclusive). Format: YYYY-MM-DD."),
    db: Session = Depends(get_db),) -> list[ExpenseResponse]:
    """List expenses, optionally filtered by category and/or date range.""" 
    try:
        return services.list_expenses(db, category_id=category_id, from_date=from_date, to_date=to_date)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get("/{expense_id}", response_model=ExpenseResponse, summary="Get an expense by ID", description="Retrieve a specific expense by its ID.")
def get_expense(expense_id: int, db: Session = Depends(get_db)) -> ExpenseResponse:
    """Get an expense by its ID."""
    expense = services.get_expense_by_id(db, expense_id)
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    return expense

@router.post("", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED, summary="Create a new expense", description="Create a new expense with the specified details.")
def create_expense(payload: ExpenseCreate, db: Session = Depends(get_db)) -> ExpenseResponse:
    """Create a new expense."""
    category = services.get_category_by_id(db, payload.category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Category does not exist")
    return services.create_expense(db, amount=payload.amount, description=payload.description, spent_on=payload.spent_on, category_id=payload.category_id)

@router.put("/{expense_id}", response_model=ExpenseResponse, summary="Update an expense", description="Update the details of an existing expense.")
def update_expense(expense_id: int, payload: ExpenseUpdate, db: Session = Depends(get_db)) -> ExpenseResponse:
    """Update an existing expense."""
    expense = services.get_expense_by_id(db, expense_id)
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    category = services.get_category_by_id(db, payload.category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Category does not exist")
    return services.update_expense(db, expense=expense, amount=payload.amount, description=payload.description, spent_on=payload.spent_on, category_id=payload.category_id)

@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete an expense", description="Delete an expense by ID. Returns 404 if the expense does not exist.")
def delete_expense(expense_id: int, db: Session = Depends(get_db)) -> Response:
    """Delete an expense."""
    expense = services.get_expense_by_id(db, expense_id)
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    services.delete_expense(db, expense)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
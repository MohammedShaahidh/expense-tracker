from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app import services
from app.database import get_db
from app.schemas import CategoryCreate, CategoryResponse, CategoryUpdate

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.get("", response_model=list[CategoryResponse], summary="List all categories",
    description="Retrieve all expense categories ordered by ID.")
def list_categories(db: Session = Depends(get_db)) -> list[CategoryResponse]:
    """List all categories."""
    return services.list_categories(db)


@router.get("/{category_id}", response_model=CategoryResponse, summary="Get a category by ID", description="Retrieve a specific category by its ID.")
def get_category(category_id: int, db: Session = Depends(get_db)) -> CategoryResponse:
    """Get a category by its ID."""
    category = services.get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return category

@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED, summary="Create a new category", description="Create a new expense category with a unique name.")
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)) -> CategoryResponse:
    """Create a new category."""
    existing = services.get_category_by_name(db, payload.name)
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category with this name already exists")
    return services.create_category(db, payload.name)


@router.put("/{category_id}", response_model=CategoryResponse, summary="Update a category", description="Update the name of an existing expense category.")
def update_category(category_id: int, payload: CategoryUpdate, db: Session = Depends(get_db)) -> CategoryResponse:
    """Update an existing category."""
    category = services.get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    existing = services.get_category_by_name(db, payload.name)
    if existing is not None and existing.id != category_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category with this name already exists")
    return services.update_category(db, category, payload.name)

@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a category", description= "Delete a category by ID. Returns 404 if missing, or 409 if the category "
        "still has expenses.")
def delete_category(category_id: int, db: Session = Depends(get_db)) -> Response:
    """Delete a category."""
    category = services.get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    if services.category_has_expenses(db, category_id):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category has associated expenses and cannot be deleted")
    services.delete_category(db, category)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
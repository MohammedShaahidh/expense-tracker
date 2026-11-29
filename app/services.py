from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Category, Expense


def list_categories(db: Session) -> list[Category]:
    """List all categories."""
    return list(db.scalars(select(Category).order_by(Category.name)).all())

def get_category_by_id(db: Session, category_id: int) -> Category | None:
    """Get a category by its ID."""
    return db.get(Category, category_id)

def get_category_by_name(db: Session, name: str) -> Category | None:
    """Get a category by its name."""
    return db.scalar(select(Category).where(func.lower(Category.name) == name.lower()))


def create_category(db: Session, name: str) -> Category:
    """Create a new category."""
    category = Category(name=name)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category

def update_category(db: Session, category: Category, name: str) -> Category:
    """Update an existing category."""
    category.name = name
    db.commit()
    db.refresh(category)
    return category


def category_has_expenses(db: Session, category_id: int) -> bool:
    """Check if a category has any associated expenses."""
    existing_expense_id = db.scalar(select(Expense.id).where(Expense.category_id == category_id).limit(1))
    return existing_expense_id is not None

def delete_category(db: Session, category: Category) -> None:
    """Delete a category."""
    db.delete(category)
    db.commit()
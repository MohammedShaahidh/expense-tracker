from datetime import date
from decimal import Decimal
import re
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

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

def list_expenses(db: Session, category_id: int | None = None, from_date: str | None = None, to_date: str | None = None) -> list[Expense]:
    """List expenses, optionally filtered by category and/or date range."""
    if from_date and to_date and from_date > to_date:
        raise ValueError("from_date cannot be later than to_date.")

    stmt = select(Expense).options(joinedload(Expense.category))

    if category_id is not None:
        stmt = stmt.where(Expense.category_id == category_id)
    if from_date is not None:
        stmt = stmt.where(Expense.spent_on >= from_date)
    if to_date is not None:
        stmt = stmt.where(Expense.spent_on <= to_date)

    stmt = stmt.order_by(Expense.spent_on.desc(), Expense.id.desc())
    return list(db.scalars(stmt).all())


def get_expense_by_id(db: Session, expense_id: int) -> Expense | None:
    stmt = select(Expense).options(joinedload(Expense.category)).where(Expense.id == expense_id)
    return db.scalar(stmt)

def create_expense(db: Session, amount: Decimal, description: str, spent_on: date, category_id: int) -> Expense:
    """Create a new expense."""
    expense = Expense(amount=amount, description=description, spent_on=spent_on, category_id=category_id)
    db.add(expense)
    db.commit()
    created = get_expense_by_id(db, expense.id)
    assert created is not None
    return created

def update_expense(db: Session, expense: Expense, amount: Decimal, description: str, spent_on: date, category_id: int) -> Expense:
    """Update an existing expense."""
    expense.amount = amount
    expense.description = description
    expense.spent_on = spent_on
    expense.category_id = category_id
    db.commit()
    updated = get_expense_by_id(db, expense.id)
    assert updated is not None
    return updated



def delete_expense(db: Session, expense: Expense) -> None:
    """Delete an expense from the database."""
    db.delete(expense)
    db.commit()
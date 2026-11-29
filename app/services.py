import calendar
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
import re
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models import Category, Expense

MONTH_PATTERN = re.compile(r"^(\d{4})-(\d{2})$")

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


def parse_month_bounds(month: str) -> tuple[date, date]:
    """Parse a month string in YYYY-MM format and return the first and last date of that month."""
    match = MONTH_PATTERN.fullmatch(month)
    if not match:
        raise ValueError("Month must be in YYYY-MM format.")

    year, month_num = int(match.group(1)), int(match.group(2))
    if year < 1 or not (1 <= month_num <= 12):
        raise ValueError("Invalid year or month.")

    _, last_day = calendar.monthrange(year, month_num)
    return date(year, month_num, 1), date(year, month_num, last_day)

def get_monthly_summary(db: Session, month: str) -> dict[str, object]:

    start_date, end_date = parse_month_bounds(month)
    expenses = list_expenses(db, from_date=start_date, to_date=end_date)

    if not expenses:
        return {"month": month, "total": Decimal("0.00"), "breakdown": []}

    category_totals: dict[str, Decimal] = {}
    total_spend = Decimal("0.00")

    for expense in expenses:
        category_name = expense.category.name
        category_totals[category_name] = category_totals.get(category_name, Decimal("0.00")) + expense.amount
        total_spend += expense.amount

    total_spend = total_spend.quantize(Decimal("0.01"))
    breakdown = []

    # Sort highest spending category first, then alphabetically for ties.
    for category_name, cat_amount in sorted(
        category_totals.items(),
        key=lambda item: (-item[1], item[0]),
    ):
        cat_total = cat_amount.quantize(Decimal("0.01"))
        percentage_decimal = ((cat_total / total_spend) * Decimal("100")).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )
        breakdown.append(
            {
                "category_name": category_name,
                "total": cat_total,
                "percentage": float(percentage_decimal),
            }
        )

    return {
        "month": month,
        "total": total_spend,
        "breakdown": breakdown,
    }
"""Repeatable database seed script for the Expense Tracker API."""

from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine
from app.models import Category, Expense

SEED_CATEGORIES: list[str] = [
    "Food",
    "Transport",
    "Rent",
    "Fun",
    "Utilities",
]

SEED_EXPENSES: list[dict[str, object]] = [
    # March 2026
    {
        "category": "Food",
        "amount": Decimal("18.50"),
        "description": "Lunch at cafe",
        "spent_on": date(2026, 3, 2),
    },
    {
        "category": "Transport",
        "amount": Decimal("45.00"),
        "description": "Monthly metro pass",
        "spent_on": date(2026, 3, 3),
    },
    {
        "category": "Rent",
        "amount": Decimal("1200.00"),
        "description": "March apartment rent",
        "spent_on": date(2026, 3, 5),
    },
    {
        "category": "Utilities",
        "amount": Decimal("95.50"),
        "description": "Electricity and water bill",
        "spent_on": date(2026, 3, 10),
    },
    {
        "category": "Food",
        "amount": Decimal("64.00"),
        "description": "Weekly groceries",
        "spent_on": date(2026, 3, 14),
    },
    {
        "category": "Fun",
        "amount": Decimal("32.00"),
        "description": "Movie tickets and snacks",
        "spent_on": date(2026, 3, 22),
    },
    # April 2026
    {
        "category": "Rent",
        "amount": Decimal("1200.00"),
        "description": "April apartment rent",
        "spent_on": date(2026, 4, 1),
    },
    {
        "category": "Food",
        "amount": Decimal("72.40"),
        "description": "Supermarket groceries",
        "spent_on": date(2026, 4, 4),
    },
    {
        "category": "Transport",
        "amount": Decimal("28.60"),
        "description": "Airport taxi ride",
        "spent_on": date(2026, 4, 9),
    },
    {
        "category": "Utilities",
        "amount": Decimal("88.00"),
        "description": "Internet and gas bill",
        "spent_on": date(2026, 4, 12),
    },
    {
        "category": "Fun",
        "amount": Decimal("55.00"),
        "description": "Board game night with friends",
        "spent_on": date(2026, 4, 18),
    },
    {
        "category": "Food",
        "amount": Decimal("24.00"),
        "description": "Coffee and pastries",
        "spent_on": date(2026, 4, 25),
    },
]


def seed_database(db: Session) -> tuple[int, int]:
    """Insert sample categories and expenses without creating duplicates."""
    categories_created = 0
    expenses_created = 0
    categories_by_name: dict[str, Category] = {}

    for category_name in SEED_CATEGORIES:
        existing_category = db.scalar(
            select(Category).where(Category.name == category_name)
        )
        if existing_category is None:
            existing_category = Category(name=category_name)
            db.add(existing_category)
            # Flush sends INSERT to SQLite so existing_category.id is populated.
            db.flush()
            categories_created += 1
        categories_by_name[category_name] = existing_category

    for item in SEED_EXPENSES:
        category = categories_by_name[str(item["category"])]
        existing_expense = db.scalar(
            select(Expense).where(
                Expense.category_id == category.id,
                Expense.amount == item["amount"],
                Expense.description == item["description"],
                Expense.spent_on == item["spent_on"],
            )
        )
        if existing_expense is None:
            expense = Expense(
                amount=item["amount"],
                description=str(item["description"]),
                spent_on=item["spent_on"],
                category_id=category.id,
            )
            db.add(expense)
            expenses_created += 1

    return categories_created, expenses_created


def main() -> None:
    """Create tables if needed and run the repeatable seed inside a transaction."""
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        categories_created, expenses_created = seed_database(db)
        db.commit()

        total_categories = len(db.scalars(select(Category)).all())
        total_expenses = len(db.scalars(select(Expense)).all())
        print(
            f"Seed complete: added {categories_created} categories and "
            f"{expenses_created} expenses. "
            f"(Totals in DB: {total_categories} categories, {total_expenses} expenses)"
        )
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated

import strawberry
from fastapi import Depends
from graphql import GraphQLError
from pydantic import ValidationError
from sqlalchemy.orm import Session
from strawberry.fastapi import GraphQLRouter

from app import services
from app.database import get_db
from app.models import Expense
from app.schemas import ExpenseCreate


def get_graphql_context(db: Session = Depends(get_db)) -> dict[str, Session]:
    """Provide the GraphQL context with the database session."""
    return {"db": db}


@strawberry.type(name="Category", description="Represents a category of expenses.")
class CategoryType:
    id: int
    name: str

    @strawberry.field(description="List of expenses associated with this category.")
    def expenses(self, info: strawberry.types.Info) -> list[ Annotated["ExpenseType", strawberry.lazy("app.graphql_schema")] ]:
        db: Session = info.context["db"]
        rows = services.list_expenses(db, category_id=self.id)
        return [ExpenseType.from_model(row) for row in rows]


@strawberry.type(name="Expense", description="Represents an expense entry.")
class ExpenseType:
    id: int
    amount: Decimal
    description: str | None
    spent_on: date
    category: CategoryType

    @classmethod
    def from_orm(cls, expense: Expense) -> "ExpenseType":
        """Create an ExpenseType instance from an Expense model."""
        return cls(
            id=expense.id,
            amount=expense.amount,
            description=expense.description,
            spent_on=expense.spent_on,
            category=CategoryType(id=expense.category.id, name=expense.category.name),
        )


@strawberry.input(description="Input for creating a new expense.")
class AddExpenseInput:
    amount: Decimal
    description: str | None
    spent_on: date
    category_id: int

@strawberry.type
class Query:
    @strawberry.field(description="List expenses with optional category and date filters.")
    def expenses(
        self,
        info: strawberry.types.Info,
        category_id: int | None = None,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> list[ExpenseType]:
        db: Session = info.context["db"]
        try:
            rows = services.list_expenses(
                db,
                category_id=category_id,
                from_date=from_date,
                to_date=to_date,
            )
        except ValueError as e:
            raise GraphQLError(str(e))
        return [ExpenseType.from_orm(row) for row in rows]

    @strawberry.field(description="List all categories.")
    def categories(self, info: strawberry.types.Info) -> list[CategoryType]:
        db: Session = info.context["db"]
        rows = services.list_categories(db)
        return [CategoryType(id=row.id, name=row.name) for row in rows]

@strawberry.type
class Mutation:
    @strawberry.mutation(description="Create a new expense.")
    def create_expense(self, info: strawberry.types.Info, input: AddExpenseInput) -> ExpenseType:
        db: Session = info.context["db"]
        try:
            validate = ExpenseCreate(
                amount=input.amount,
                description=input.description,
                spent_on=input.spent_on,
                category_id=input.category_id,
            )
        except ValidationError as e:
            raise GraphQLError(f"Validation error: {e}")

        db: Session = info.context["db"]
        category = services.get_category_by_id(db, validate.category_id)
        if not category:
            raise GraphQLError("Category does not exist")   

        created = services.create_expense(
            db,
            amount=validate.amount,
            description=validate.description,
            spent_on=validate.spent_on,
            category_id=validate.category_id,
        )
        return ExpenseType.from_orm(created)

    @strawberry.mutation(description="Delete an expense by ID.")
    def delete_expense(self, info: strawberry.types.Info, id: int) -> bool:
        db: Session = info.context["db"]
        expense = services.get_expense_by_id(db, id)
        if not expense:
            raise GraphQLError("Expense not found")
        services.delete_expense(db, expense)
        return True


schema = strawberry.Schema(query=Query, mutation=Mutation)

graphql_router = GraphQLRouter(schema, context_getter=get_graphql_context, graphql_ide="graphiql")
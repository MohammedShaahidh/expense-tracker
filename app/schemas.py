from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict, field_validator


class CategoryBase(BaseModel):

    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="The name of the category(Unique).",
        example=["Food"],
    )

    @field_validator("name")
    @classmethod
    def strip_and_validate_name(cls, value: str) -> str:
        """Strip whitespace and validate the name."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Category name cannot be empty or whitespace.")
        return cleaned

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(CategoryBase):
    pass

class CategoryResponse(CategoryBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class ExpenseBase(BaseModel):

    amount: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2,
        description="Positive monetary amount (up to 2 decimal places).",
        examples=["125.50"]
    )
    description: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Non-empty description of the expense.",
        examples=["Lunch"],
    )
    spent_on: date = Field(
        ...,
        description="Date the expense occurred in ISO format (YYYY-MM-DD).",
        examples=["2026-03-12"],
    )
    category_id: int = Field(
        ...,
        gt=0,
        description="ID of an existing category.",
        examples=[1],
    )
    @field_validator("description")
    @classmethod
    def strip_and_validate_description(cls, value: str) -> str:
        """Trim surrounding whitespace and reject blank descriptions."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Expense description cannot be empty or whitespace.")
        return cleaned

class ExpenseCreate(ExpenseBase):
    pass

class ExpenseUpdate(ExpenseBase):
    pass

class ExpenseResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    amount: Decimal
    description: str
    spent_on: date
    category_id: int
    category: CategoryResponse

class CategorySummaryItem(BaseModel):

    category_name: str
    total: Decimal
    percentage: float

class MonthlySummaryResponse(BaseModel):

    month: str
    total: Decimal
    breakdown: list[CategorySummaryItem]
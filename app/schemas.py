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
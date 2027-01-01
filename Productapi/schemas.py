from datetime import datetime
from decimal import Decimal
from pydantic import (BaseModel, ConfigDict, Field, model_validator,
)
from typing import List, Dict

class BaseSchema(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


class ProductCreate(BaseSchema):
    name: str = Field(..., min_length=1, max_length=100, description="e.g: washing machine")
    price: Decimal = Field(..., gt=0, max_digits=12, decimal_places=2, description="e.g: $99")
    stock: int = Field(..., ge=0, description="e.g: 12")
    description: str = Field(
        ...,
        min_length=10,
        max_length=500,
        description="e.g: 8 kg washishing amchine with automatic features",
    )
    category: str = Field(..., min_length=1, max_length=100, description="e.g: electorincs, garements")
    brand: str = Field(..., min_length=1, description="e.g: samsung")
    sku: str = Field(..., min_length=1, description="e.g: SAM-S25-256")
    is_active: bool = True
    discount: Decimal = Field(default=Decimal("0"), ge=0, le=100, decimal_places=2, max_digits=5)
    weight: float | None = Field(default=None, gt=0)
    color: str | None = Field(default=None)
    warranty: int | None = Field(default=None, gt=0)


class UpdateProduct(BaseSchema):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, min_length=10, max_length=500)
    price: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2,
    )
    stock: int | None = Field(default=None, ge=0)
    category: str | None = Field(default=None, min_length=1, max_length=100)
    brand: str | None = Field(default=None, min_length=1, max_length=100)
    sku: str | None = Field(default=None, min_length=1, max_length=100)
    is_active: bool | None = Field(default=None)
    discount: Decimal | None = Field(
        default=None,
        ge=0,
        le=100,
        decimal_places=2,
        max_digits=5,
    )
    weight: float | None = Field(default=None, gt=0)
    color: str | None = Field(default=None, min_length=1, max_length=50)
    warranty: int | None = Field(default=None, gt=0)
    warranty: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_patch_request(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")

        required_fields = {
            "name",
            "description",
            "price",
            "stock",
            "category",
            "brand",
            "sku",
            "is_active",
            "discount",
        }
        for field_name in required_fields:
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")

        return self


class ProductPublicResponse(BaseModel):
    id: int
    name: str
    description: str
    price: Decimal
    category: str
    brand: str
    discount: Decimal = Decimal("0")
    color: str | None = None
    weight: float | None = None
    warranty: int | None = None


class ProductSellerResponse(ProductPublicResponse):
    sku: str
    stock: int
    is_active: bool
    created_at: datetime


class ProductListResponse(BaseModel):
    items: List[ProductPublicResponse]
    total: int
    skip: int
    limit: int
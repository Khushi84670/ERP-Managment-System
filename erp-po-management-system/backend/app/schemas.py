"""Pydantic schemas for request/response validation."""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field


# ----- User / Auth -----
class UserBase(BaseModel):
    email: str
    name: Optional[str] = None


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: int
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Optional[UserResponse] = None


class LoginRequest(BaseModel):
    email: str
    name: Optional[str] = None  # Simulated Google login


# ----- Vendor -----
class VendorBase(BaseModel):
    name: str
    contact: Optional[str] = None
    rating: Optional[Decimal] = Field(default=0, ge=0, le=5)


class VendorCreate(VendorBase):
    pass


class VendorResponse(VendorBase):
    id: int
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True


# ----- Product -----
class ProductBase(BaseModel):
    name: str
    sku: str
    unit_price: Decimal
    stock_level: Optional[int] = 0
    category: Optional[str] = None


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    id: int
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True


# ----- Purchase Order Item -----
class POItemBase(BaseModel):
    product_id: int
    quantity: int
    price: Decimal


class POItemCreate(POItemBase):
    pass


class POItemResponse(POItemBase):
    id: int
    po_id: int
    product_name: Optional[str] = None
    class Config:
        from_attributes = True


# ----- Purchase Order -----
class POBase(BaseModel):
    reference_no: str
    vendor_id: int
    status: Optional[str] = "draft"


class POCreate(BaseModel):
    reference_no: str
    vendor_id: int
    status: Optional[str] = "draft"
    items: List[POItemCreate]


class POUpdate(BaseModel):
    status: Optional[str] = None


class POResponse(BaseModel):
    id: int
    reference_no: str
    vendor_id: int
    total_amount: Decimal
    status: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    vendor_name: Optional[str] = None
    items: Optional[List[POItemResponse]] = []
    class Config:
        from_attributes = True


# ----- AI -----
class AIDescriptionRequest(BaseModel):
    product_name: str
    category: Optional[str] = "General"


class AIDescriptionResponse(BaseModel):
    description: str

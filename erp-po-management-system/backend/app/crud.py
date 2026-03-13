"""CRUD operations and business logic."""
from decimal import Decimal
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select

from app import models, schemas


TAX_RATE = Decimal("0.05")


def calculate_total(items: List[dict]) -> tuple[Decimal, Decimal, Decimal]:
    """
    Business logic: Compute subtotal, tax, and final total.
    total = sum(price * quantity)
    tax = total * 0.05
    final_total = total + tax
    """
    try:
        subtotal = sum(
            Decimal(str(item["price"])) * int(item["quantity"])
            for item in items
        )
        tax = (subtotal * TAX_RATE).quantize(Decimal("0.01"))
        final_total = (subtotal + tax).quantize(Decimal("0.01"))
        return subtotal, tax, final_total
    except (KeyError, TypeError, ValueError) as e:
        raise ValueError(f"Invalid item data for total calculation: {e}") from e


# ----- Vendors -----
def get_vendor(db: Session, vendor_id: int) -> Optional[models.Vendor]:
    return db.query(models.Vendor).filter(models.Vendor.id == vendor_id).first()


def get_vendors(db: Session, skip: int = 0, limit: int = 100) -> List[models.Vendor]:
    return db.query(models.Vendor).offset(skip).limit(limit).all()


def create_vendor(db: Session, vendor: schemas.VendorCreate) -> models.Vendor:
    db_vendor = models.Vendor(**vendor.model_dump())
    db.add(db_vendor)
    db.commit()
    db.refresh(db_vendor)
    return db_vendor


# ----- Products -----
def get_product(db: Session, product_id: int) -> Optional[models.Product]:
    return db.query(models.Product).filter(models.Product.id == product_id).first()


def get_products(db: Session, skip: int = 0, limit: int = 100) -> List[models.Product]:
    return db.query(models.Product).offset(skip).limit(limit).all()


def create_product(db: Session, product: schemas.ProductCreate) -> models.Product:
    db_product = models.Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


# ----- Purchase Orders -----
def get_po(db: Session, po_id: int) -> Optional[models.PurchaseOrder]:
    return db.query(models.PurchaseOrder).filter(models.PurchaseOrder.id == po_id).first()


def get_po_by_reference(db: Session, reference_no: str) -> Optional[models.PurchaseOrder]:
    return db.query(models.PurchaseOrder).filter(
        models.PurchaseOrder.reference_no == reference_no
    ).first()


def get_purchase_orders(
    db: Session, skip: int = 0, limit: int = 100, status: Optional[str] = None
) -> List[models.PurchaseOrder]:
    q = db.query(models.PurchaseOrder)
    if status:
        q = q.filter(models.PurchaseOrder.status == status)
    return q.order_by(models.PurchaseOrder.created_at.desc()).offset(skip).limit(limit).all()


def create_purchase_order(db: Session, po: schemas.POCreate) -> models.PurchaseOrder:
    try:
        items_data = [{"price": i.price, "quantity": i.quantity} for i in po.items]
        _, _, final_total = calculate_total(items_data)
    except ValueError as e:
        raise e

    db_po = models.PurchaseOrder(
        reference_no=po.reference_no,
        vendor_id=po.vendor_id,
        total_amount=final_total,
        status=po.status or "draft",
    )
    db.add(db_po)
    db.commit()
    db.refresh(db_po)

    for item in po.items:
        db_item = models.PurchaseOrderItem(
            po_id=db_po.id,
            product_id=item.product_id,
            quantity=item.quantity,
            price=item.price,
        )
        db.add(db_item)
    db.commit()

    db.refresh(db_po)
    return db_po


def update_po_status(db: Session, po_id: int, status: str) -> Optional[models.PurchaseOrder]:
    db_po = get_po(db, po_id)
    if not db_po:
        return None
    db_po.status = status
    db.commit()
    db.refresh(db_po)
    return db_po


# ----- Users (for auth) -----
def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    db_user = models.User(**user.model_dump())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_or_create_user(db: Session, email: str, name: Optional[str] = None) -> models.User:
    user = get_user_by_email(db, email)
    if user:
        return user
    return create_user(db, schemas.UserCreate(email=email, name=name or email))

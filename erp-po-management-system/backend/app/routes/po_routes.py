"""Purchase Order REST API routes."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app import schemas, crud, auth

router = APIRouter(prefix="/purchase-orders", tags=["Purchase Orders"])


def _po_to_response(po, db) -> schemas.POResponse:
    vendor = crud.get_vendor(db, po.vendor_id)
    items = []
    for it in po.items:
        prod = crud.get_product(db, it.product_id)
        items.append(
            schemas.POItemResponse(
                id=it.id,
                po_id=it.po_id,
                product_id=it.product_id,
                quantity=it.quantity,
                price=it.price,
                product_name=prod.name if prod else None,
            )
        )
    return schemas.POResponse(
        id=po.id,
        reference_no=po.reference_no,
        vendor_id=po.vendor_id,
        total_amount=po.total_amount,
        status=po.status,
        created_at=po.created_at,
        updated_at=po.updated_at,
        vendor_name=vendor.name if vendor else None,
        items=items,
    )


@router.get("", response_model=List[schemas.POResponse])
def list_purchase_orders(
    skip: int = 0,
    limit: int = 100,
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: schemas.UserResponse = Depends(auth.get_current_user),
):
    try:
        pos = crud.get_purchase_orders(db, skip=skip, limit=limit, status=status_filter)
        return [_po_to_response(po, db) for po in pos]
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("", response_model=schemas.POResponse, status_code=status.HTTP_201_CREATED)
def create_purchase_order(
    po: schemas.POCreate,
    db: Session = Depends(get_db),
    current_user: schemas.UserResponse = Depends(auth.get_current_user),
):
    try:
        if not po.items:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="At least one item required")
        existing = crud.get_po_by_reference(db, po.reference_no)
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reference number already exists")
        vendor = crud.get_vendor(db, po.vendor_id)
        if not vendor:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found")
        for item in po.items:
            if not crud.get_product(db, item.product_id):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Product id {item.product_id} not found",
                )
        created = crud.create_purchase_order(db, po)
        return _po_to_response(created, db)
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/{po_id}", response_model=schemas.POResponse)
def get_purchase_order(
    po_id: int,
    db: Session = Depends(get_db),
    current_user: schemas.UserResponse = Depends(auth.get_current_user),
):
    po = crud.get_po(db, po_id)
    if not po:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase order not found")
    return _po_to_response(po, db)


@router.patch("/{po_id}", response_model=schemas.POResponse)
def update_po_status(
    po_id: int,
    body: schemas.POUpdate,
    db: Session = Depends(get_db),
    current_user: schemas.UserResponse = Depends(auth.get_current_user),
):
    if body.status is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="status required")
    valid = ("draft", "submitted", "approved", "rejected", "received")
    if body.status not in valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Status must be one of {valid}")
    updated = crud.update_po_status(db, po_id, body.status)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase order not found")
    return _po_to_response(updated, db)

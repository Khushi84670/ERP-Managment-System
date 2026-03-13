"""ERP Purchase Order Management System - FastAPI application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app import models  # noqa: F401 - register models with Base
from app.routes import vendor_routes, product_routes, po_routes, auth_routes, ai_routes

# Create tables if they don't exist (use init_db.sql for full schema in production)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ERP PO Management System",
    description="Purchase Order microservice with Vendors, Products, and POs",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(vendor_routes.router)
app.include_router(product_routes.router)
app.include_router(po_routes.router)
app.include_router(ai_routes.router)


@app.get("/")
def root():
    return {"message": "ERP PO Management API", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}

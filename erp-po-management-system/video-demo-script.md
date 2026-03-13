# Video Demo Script – ERP PO Management System

Use this script to record a short walkthrough of the application.

---

## 1. Introduction (≈30 sec)

- "This is the ERP Purchase Order Management System: a microservice that manages vendors, products, and purchase orders."
- "Stack: FastAPI backend, PostgreSQL, and a Bootstrap frontend with JWT auth and an optional AI feature for product descriptions."

---

## 2. Backend & Database (≈1 min)

- Show project structure: `backend/app/`, `frontend/`, `init_db.sql`, `README.md`.
- "The database is defined in `init_db.sql`: vendors, products, purchase_orders, purchase_order_items, and users for auth."
- Start backend: `cd backend && uvicorn app.main:app --reload --port 8000`.
- Open **http://localhost:8000/docs** and briefly show:
  - `POST /auth/login`
  - `GET /vendors`, `POST /vendors`
  - `GET /products`, `POST /products`
  - `GET /purchase-orders`, `POST /purchase-orders`
- Mention that all these endpoints (except login) require a Bearer token.

---

## 3. Login (≈30 sec)

- "We simulate Google OAuth with email and optional name; the server returns a JWT."
- In Swagger: `POST /auth/login` with body `{ "email": "demo@example.com", "name": "Demo User" }`.
- Copy the `access_token`, click "Authorize", paste as Bearer token, then close.

---

## 4. Create Vendor & Product (≈45 sec)

- `POST /vendors`: `{ "name": "Demo Vendor", "contact": "vendor@demo.com", "rating": 4.5 }` → note the returned `id`.
- `POST /products`: `{ "name": "Demo Widget", "sku": "DEMO-001", "unit_price": 29.99, "stock_level": 50, "category": "Widgets" }` → note the returned `id`.

---

## 5. Create PO via API (≈30 sec)

- `POST /purchase-orders` with:
  - `reference_no`: "PO-DEMO-001"
  - `vendor_id`: vendor id from step 4
  - `items`: `[{ "product_id": <product id>, "quantity": 5, "price": 29.99 }]`
- Show response: `total_amount` includes 5% tax (subtotal + tax).
- Optionally `GET /purchase-orders` to show the new PO in the list.

---

## 6. Frontend – Dashboard (≈45 sec)

- Serve frontend (e.g. `cd frontend && python -m http.server 3000`), open **http://localhost:3000**.
- "If not logged in, we see the login form (simulated Google)."
- Enter email and name, click "Sign in" → redirect to dashboard.
- Dashboard shows a table: Reference No, Vendor, Total Amount, Status.
- Point out sidebar: Dashboard, Create PO, Logout.

---

## 7. Frontend – Create PO (≈1 min)

- Go to "Create PO".
- Fill Reference No (e.g. "PO-2024-002"), select Vendor from dropdown.
- "Add Product" adds a row: Product dropdown, Quantity, Price, Remove.
- Select a product; quantity and price fill; change quantity/price and show that Subtotal, Tax (5%), and Total update automatically.
- Click "Auto Description": "This calls the AI endpoint with product name and category and shows the generated description below the product."
- Click "Create PO" → redirect to dashboard; new PO appears in the table.

---

## 8. Wrap-up (≈20 sec)

- "We covered: database schema, REST API with JWT, total calculation with tax, dashboard and create-PO UI with dynamic rows and live total, and the AI Auto Description feature."
- "For full setup and API details, see the README."

---

**Total suggested length:** ~5–6 minutes.

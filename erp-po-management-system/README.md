# ERP Purchase Order (PO) Management System

A microservice-based Purchase Order Management System that integrates **Vendors**, **Products**, and **Purchase Orders** with JWT authentication and optional AI-powered product descriptions.

---

## Project Overview

- **Backend**: Python FastAPI with PostgreSQL
- **Frontend**: HTML5, CSS3, Bootstrap 5, Vanilla JavaScript
- **Auth**: JWT (simulated Google OAuth login)
- **AI**: Gemini API or mock for "Auto Description" on products

---

## Tech Stack

| Layer    | Technology                          |
|----------|-------------------------------------|
| Backend  | Python 3.x, FastAPI                 |
| Database | PostgreSQL                          |
| Frontend | HTML5, CSS3, Bootstrap 5, Vanilla JS |
| Auth     | JWT (Bearer token)                  |
| AI       | Google Gemini API (or mock)         |

---

## Database Schema

### Tables

1. **users** – For JWT auth (email, name).
2. **vendors** – `id`, `name`, `contact`, `rating`.
3. **products** – `id`, `name`, `sku`, `unit_price`, `stock_level`, `category`.
4. **purchase_orders** – `id`, `reference_no`, `vendor_id` (FK → vendors), `total_amount`, `status`.
5. **purchase_order_items** – `id`, `po_id` (FK → purchase_orders), `product_id` (FK → products), `quantity`, `price`.

### Business Logic

- **Total calculation**: `subtotal = sum(price × quantity)`, `tax = subtotal × 0.05`, `final_total = subtotal + tax`.
- `PurchaseOrders.total_amount` is set automatically when a PO is created.

---

## How to Run

### Prerequisites

- Python 3.10+
- PostgreSQL
- (Optional) Gemini API key for AI descriptions

### 1. Database

Create a database and run the schema:

```bash
createdb erp_po_db
psql -d erp_po_db -f backend/init_db.sql
```

Set the connection string (default shown):

```bash
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/erp_po_db"
```

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: **http://localhost:8000/docs**

### 3. Frontend

Serve the frontend folder with any static server. Examples:

```bash
cd frontend
python -m http.server 3000
# or: npx serve . -p 3000
```

Open **http://localhost:3000**. To point at the API, set:

```html
<script>window.API_BASE = 'http://localhost:8000';</script>
```

Or use the default (already set in the app): `http://localhost:8000`.  
If the frontend is on another origin, ensure CORS is allowed (the backend allows all origins for development).

### 4. Optional: Gemini AI

```bash
export GEMINI_API_KEY="your-api-key"
```

If not set, the "Auto Description" feature uses a mock response.

---

## API Endpoints

| Method | Endpoint                    | Description              |
|--------|-----------------------------|--------------------------|
| POST   | `/auth/login`               | Login (email + optional name), returns JWT |
| GET    | `/vendors`                  | List vendors (auth)      |
| POST   | `/vendors`                  | Create vendor (auth)     |
| GET    | `/products`                 | List products (auth)     |
| POST   | `/products`                 | Create product (auth)   |
| GET    | `/purchase-orders`         | List POs (auth)          |
| POST   | `/purchase-orders`         | Create PO (auth)         |
| GET    | `/purchase-orders/{id}`    | Get one PO (auth)        |
| PATCH  | `/purchase-orders/{id}`    | Update PO status (auth)  |
| POST   | `/ai/product-description`  | Generate product description (auth) |

All protected routes require header: `Authorization: Bearer <token>`.

---

## Example Workflow

1. **Create Vendor**  
   POST `/vendors` with `{ "name": "Acme Inc", "contact": "acme@example.com", "rating": 4.5 }`.

2. **Create Product**  
   POST `/products` with `{ "name": "Widget A", "sku": "WGT-001", "unit_price": 25.00, "stock_level": 100, "category": "Widgets" }`.

3. **Login**  
   POST `/auth/login` with `{ "email": "user@example.com", "name": "User" }` → copy `access_token`.

4. **Create PO**  
   POST `/purchase-orders` with:
   - `reference_no`: e.g. `PO-2024-001`
   - `vendor_id`: ID from step 1
   - `items`: `[{ "product_id": <id>, "quantity": 10, "price": 25.00 }]`  
   Total is computed (subtotal + 5% tax) and stored in `total_amount`.

5. **Frontend**  
   Use Dashboard to view POs and Create PO page to add vendors/products and submit new POs. Use "Auto Description" on a product to call the AI endpoint.

---

## Repository Structure

```
erp-po-management-system/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── crud.py
│   │   ├── auth.py
│   │   ├── ai_service.py
│   │   └── routes/
│   │       ├── vendor_routes.py
│   │       ├── product_routes.py
│   │       ├── po_routes.py
│   │       ├── auth_routes.py
│   │       └── ai_routes.py
│   ├── requirements.txt
│   └── init_db.sql
├── frontend/
│   ├── index.html
│   ├── create-po.html
│   ├── css/
│   │   └── styles.css
│   └── js/
│       ├── api.js
│       ├── po.js
│       └── auth.js
├── README.md
└── video-demo-script.md
```

---

## UI

- **Bootstrap 5** for layout and components.
- **Flexbox/Grid** for responsive sidebar + main content.
- Dashboard: table of POs (Reference No, Vendor, Total Amount, Status).
- Create PO: vendor dropdown, dynamic product rows (Add Product, Quantity, Price, Remove), live total (subtotal, tax, total), and "Auto Description" button that calls the AI and shows the result under the product.

---

## License

MIT (or as specified by your organization).

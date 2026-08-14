# AdInventory — Django Inventory & Invoice Management System

A robust, RESTful inventory and invoice management backend built with **Django 6.1** and **Django REST Framework**. Features multi-product invoices, automatic stock movement tracking, customer categorization, JWT authentication, and insightful analytics endpoints.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Data Models](#data-models)
- [Getting Started](#getting-started)
- [API Endpoints](#api-endpoints)
- [Authentication](#authentication)
- [Permissions](#permissions)
- [Seeding Dummy Data](#seeding-dummy-data)
- [Contributing](#contributing)
- [License](#license)

---

## Features

### 🏬 Product & Category Management
- Hierarchical product categories with descriptions
- Full CRUD for products with SKU, pricing, stock, and active status
- Category filtering and search/ordering on product listings

### 👥 Customer Management
- Customer categories (Retail, Wholesale, VIP, Corporate, Seasonal, …)
- Rich customer profiles: company, email, phone, address, city, notes
- Active/inactive toggling and category-based filtering

### 🧾 Multi-Product Invoicing
- One invoice → many `InvoiceItem` records via nested serializer writes
- Automatic **subtotal** and **total_amount** recalculation
- **Duplicate product prevention** within the same invoice
- **Stock availability validation** before create/update
- Auto **stock deduction** on invoice creation (Inventory `OUT` movements)
- Auto **stock restoration** when items are removed on update
- Auto **stock adjustment** when item quantities change on update
- Search by customer, company, email, product name, notes; filter by customer or category

### 📦 Inventory (Stock Movement Tracking)
- Three movement types: `IN` (stock in), `OUT` (stock out), `ADJUST` (direct adjustment)
- Movement reference field (e.g., Invoice #12) + free-form notes
- Atomic stock updates: product `quantity` is always kept in sync with movements
- Filter by product or movement type; search/order available

### 📊 Analytics Endpoints
| Endpoint | Description |
|---|---|
| `invoices/summary/` | Total invoices, subtotal, sales, and products sold (respects current filters) |
| `invoices/top-customers/` | Top spenders with total spent, invoice count, items purchased |
| `inventory/stock-summary/` | Stock value, low-stock/out-of-stock product counts (configurable threshold) |

### 🔐 Accounts & JWT Auth
- Custom `CustomUser` model with **email-based login** (no username required)
- JWT access + refresh tokens via `djangorestframework-simplejwt`
- `/api/accounts/users/me` — read/update own profile
- `/api/accounts/users/me/change-password` — secure password change with validation

### 🛡️ Granular Permissions
- **IsStaffOrReadOnly**: staff can write; everyone else reads (products, categories, inventory movements)
- **InvoicePermission**: authenticated users create; staff edit/delete; public read-only
- All create actions auto-set `created_by` to the current user

---

## Tech Stack

| Layer | Library | Version |
|---|---|---|
| Framework | Django | 6.1 |
| API | Django REST Framework | 3.18.0 |
| Auth | djangorestframework-simplejwt | 5.5.1 |
| JWT | PyJWT | 2.13.0 |
| Database | SQLite (default, swappable) | — |
| Server ASGI / WSGI | asgi / wsgi | — |

---

## Project Structure

```
inventory/
├── adinventory/              # Django project config (settings, urls, wsgi, asgi)
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── accounts/                 # Users, customers & auth
│   ├── management/commands/seed_dummy_data.py
│   ├── models.py             # CustomUser, CustomerCategory, Customer
│   ├── serializer.py
│   ├── views.py
│   ├── urls.py
│   ├── managers.py
│   └── permissions.py
├── products/                 # Categories & products
│   ├── models.py             # Category, Product
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── permissions.py
├── inventory/                # Invoices, invoice items, stock movements
│   ├── models.py             # Invoice, InvoiceItem, Inventory
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── permissions.py
├── manage.py
└── README.md
```

---

## Data Models

### Core Entities & Relationships

```
CustomUser (1) ────< created_by ────> (*) Product / Invoice / Customer / Inventory

Category (1) ────< products ────> (*) Product

CustomerCategory (1) ────< customers ────> (*) Customer

Customer (1) ────< invoices ────> (*) Invoice
Invoice  (1) ────< items    ────> (*) InvoiceItem  (unique together: invoice+product)
Product  (1) ────< invoice_items ──> (*) InvoiceItem

Product  (1) ────< inventory_movements ──> (*) Inventory (IN / OUT / ADJUST)
```

### Model Highlights

- **Invoice.calculate_totals()** — aggregates `InvoiceItem.subtotal` → `subtotal`, `total_amount`
- **InvoiceItem.save()** — auto-computes `subtotal = quantity * unit_price`
- **Inventory.create()** — atomic update of `Product.quantity` based on `movement_type`
- **InvoiceSerializer.create/update** — orchestrates stock deductions, adjustments, and restoration

---

## Getting Started

### Prerequisites

- Python **3.12+**
- `venv` or equivalent virtual environment tool

### 1. Clone & Setup

```bash
git clone <your-repo-url>
cd inventory

python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS / Linux:
source venv/bin/activate

pip install Django==6.1 djangorestframework==3.18.0 djangorestframework-simplejwt==5.5.1 PyJWT==2.13.0 asgiref sqlparse tzdata
```

### 2. Migrations & Run Server

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

The API is now live at `http://localhost:8000/api/`.

### 3. Create a Superuser

```bash
python manage.py createsuperuser
```

Admin interface: `http://localhost:8000/admin/`

---

## API Endpoints

Base URL prefixes:
- Auth: `/api/`
- Accounts: `/api/accounts/`
- Products: `/api/products/`
- Inventory: `/api/inventory/`

All list endpoints support DRF `search`, `ordering`, and pagination (via `?page=&page_size=` when enabled).

### 🔑 Authentication

| Method | Endpoint | Body |
|---|---|---|
| `POST` | `/api/token/` | `{ "email": "...", "password": "..." }` → returns `access` / `refresh` |
| `POST` | `/api/token/refresh/` | `{ "refresh": "..." }` → new `access` token |

Use the access token in subsequent requests:
```
Authorization: Bearer <access_token>
```

### 👤 Accounts (`/api/accounts/`)

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET/PUT/PATCH | `users/me/` | Authenticated | View/update own profile |
| POST | `users/me/change-password/` | Authenticated | Change password (old + new + confirm) |
| GET/POST | `customers/categories/` | Authenticated | List/create customer categories |
| GET/PUT/PATCH/DELETE | `customers/categories/{id}/` | Authenticated | Category detail |
| GET/POST | `customers/` | Authenticated | List/create customers; filters `?category=`, `?active=` |
| GET/PUT/PATCH/DELETE | `customers/{id}/` | Authenticated | Customer detail |

### 🛍️ Products (`/api/products/`)

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET/POST | `categories/` | GET public / POST staff | List/create product categories |
| GET/PUT/PATCH/DELETE | `categories/{id}/` | GET public / write staff | Category detail |
| GET/POST | `products/` | GET public / POST staff | List/create products; filter `?category=` |
| GET/PUT/PATCH/DELETE | `products/{id}/` | GET public / write staff | Product detail |

### 📦 Inventory & Invoices (`/api/inventory/`)

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET/POST | `invoices/` | GET public / POST auth | List/create invoices; filters `?customer=`, `?product=`, `?customer_category=` |
| GET/PUT/PATCH/DELETE | `invoices/{id}/` | GET public / write staff | Invoice detail (including nested items) |
| GET | `invoices/summary/` | Authenticated | Aggregated totals (sales, products sold, etc.) |
| GET | `invoices/top-customers/` | Authenticated | Top N customers (`?limit=10`) |
| GET/POST | `inventory/` | GET public / POST staff | Stock movements; filters `?product=`, `?type=IN\|OUT\|ADJUST` |
| GET | `inventory/stock-summary/` | Authenticated | Stock value & low/out-of-stock counts (`?threshold=10`) |

### Invoice Create/Update Example (Multi-Product)

```json
POST /api/inventory/invoices/
Authorization: Bearer <token>
Content-Type: application/json

{
  "customer": 1,
  "notes": "Priority shipping requested",
  "items": [
    { "product": 5,  "quantity": 2, "unit_price": "129.50" },
    { "product": 11, "quantity": 1, "unit_price": "449.00" }
  ]
}
```

Response includes auto-computed `subtotal`, `total_amount`, each item's `subtotal`, nested customer + product read-only fields, and generated `Inventory` `OUT` movements (with references `Invoice #N`).

---

## Permissions Summary

| Resource | Read | Create | Edit/Delete |
|---|---|---|---|
| Product Categories | Public | Staff | Staff |
| Products | Public | Staff | Staff |
| Customers (+ categories) | Authenticated | Authenticated | Authenticated |
| Invoices | Public | Authenticated | Staff |
| Inventory Movements | Public | Staff | (POST-only) |
| Own User Profile | Owner only | — | Owner only |

Permission classes live in:
- [products/permissions.py](file:///d:/ostad/inventory/products/permissions.py)
- [inventory/permissions.py](file:///d:/ostad/inventory/inventory/permissions.py)

---

## Seeding Dummy Data

A custom management command ships with the project to quickly populate a demo database (5 categories, 22 products, 5 customer categories, 16 customers, optional sample invoices + movements, and an admin account).

```bash
# Basic seed (categories + products + customer categories + customers)
python manage.py seed_dummy_data

# Also generate sample invoices with stock movements
python manage.py seed_dummy_data --with-invoices

# Wipe existing seeded data first (users are preserved)
python manage.py seed_dummy_data --fresh --with-invoices
```

The command auto-creates a demo admin account if none exists:
- **Email:** `admin@example.com`
- **Password:** `admin12345`

Source: [seed_dummy_data.py](file:///d:/ostad/inventory/accounts/management/commands/seed_dummy_data.py)

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m 'feat: add my feature'`
4. Push to the branch: `git push origin feature/my-feature`
5. Open a Pull Request

### Project Conventions

- **Nested serializers** for write operations on compound resources (see `InvoiceSerializer`)
- `select_related` / `prefetch_related` on list viewsets for N+1 safety
- String-based foreign keys (`'app.Model'`) across apps to avoid circular imports
- `created_by` auto-populated via `serializers.CurrentUserDefault()` or `perform_create()`
- Invoice stock mutations are **transactionally aware** and mirror `Inventory` movements

---

## License

This project is provided as-is for demonstration and internal use. Adapt and extend freely for your inventory workflows.

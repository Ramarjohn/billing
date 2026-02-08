# Billing System

A Django-based billing application with product management, bill generation, denomination tracking, and async email invoicing via Celery.

## Features

- **Products**: Database schema with name, product ID, available stocks, price, and tax percentage
- **Billing Page (Page 1)**: Customer email, dynamic product rows (Add New), denomination counts, paid amount
- **Bill Summary (Page 2)**: Calculated totals, balance to return, denomination breakdown
- **Async Email**: Invoice sent to customer email in background using Celery
- **Previous Purchases**: View purchases by customer email, click to see items

## Requirements

- Python 3.10+
- Redis (for Celery broker)

## Setup

1. Create and activate virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or: venv\Scripts\activate  # Windows
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run migrations:
   ```bash
   python manage.py migrate
   ```

4. Seed data (products and denominations):
   ```bash
   python manage.py seed_data
   ```

## Running the Application

**Terminal 1 - Django server:**
```bash
python manage.py runserver
```

**Terminal 2 - Redis (required for Celery):**
```bash
redis-server
```

**Terminal 3 - Celery worker:**
```bash
celery -A billing_project worker -l info
```

> **Note:** If Redis is not running, the app will fall back to sending invoices synchronously (blocking) so you can still test without Celery.

## Usage

1. Open http://127.0.0.1:8000/ for the billing page
2. Enter customer email
3. Add products: Product ID + Quantity (click "Add New" for more rows)
4. Enter denomination counts received from customer
5. Enter amount paid
6. Click "Generate Bill" - redirects to summary and triggers email
7. Use "View Purchases" to search by customer email and view purchase history

## Environment Variables (Optional)

- `CELERY_BROKER_URL` - Redis URL (default: redis://localhost:6379/0)
- `EMAIL_BACKEND` - Use `django.core.mail.backends.console.EmailBackend` for dev (prints to console)
- `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` - For real SMTP
- `DEBUG` - Set to False in production

## Seed Data

- **Products**: P001-P008 (Rice, Wheat, Sugar, Tea, Oil, Pulses, Salt, Soap)
- **Denominations**: ₹2000, ₹500, ₹200, ₹100, ₹50, ₹20, ₹10, ₹5, ₹2, ₹1

## Admin

Access Django admin at http://127.0.0.1:8000/admin/ (create superuser with `python manage.py createsuperuser`)

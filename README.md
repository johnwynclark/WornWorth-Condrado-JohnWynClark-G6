# WornWorth: A Sustainable Secondhand Clothing Marketplace

CSIT327 Information Management II. Full-stack Django (templates) + PostgreSQL / Supabase. SQLite is not used.

## Features
**Standard features (Project Development 1):** account registration, login/logout, role-based dashboards (Buyer, Seller, Admin), user profile.

**Core feature (Project Development 2): Clothing Listings and Ordering.** The marketplace's main flow, end to end:

| Role | What they can do |
|------|------------------|
| Seller | Create, view, edit, publish/deactivate and delete clothing listings (title, category, size, condition, price, stock). Upload up to 6 photos, choose the main photo. See orders for their items, then confirm, process and ship them. |
| Buyer | Browse active listings with search, category/size/condition/price filters and sorting. Open an item, check out with a saved or new delivery address, track the order, cancel it while Pending or Confirmed, and confirm receipt once shipped. |
| Admin | Moderate all listings (remove or restore, BR-29) and monitor all orders. |

Business rules enforced (SDD numbering): BR-05 delivery info required, BR-06 one seller per listing, BR-07 listing needs details and a photo before publishing, BR-08 sellers edit only their own listings, BR-09/BR-12 only active listings with stock can be bought, BR-10/BR-14 stock never goes negative or oversold (row lock in a transaction), BR-11 no buying your own listing, BR-17 order total = subtotal + delivery fee, BR-18 price saved at purchase time, BR-19 unique order reference, BR-22/BR-23 cancel only while Pending/Confirmed, BR-29 only admins remove listings, BR-30 orders are kept when a listing is deactivated.

**Not in this phase:** shopping cart, online payments, delivery tracking numbers, reviews.

### Hardening (Project Development 3)
No new features; the existing ones were made harder to break:
- **Errors:** custom 404, 403 and 500 pages (no debug pages when `DJANGO_DEBUG` is off); unknown or non-numeric IDs return 404.
- **Access:** login and role checks inside every view; users reach only their own orders, listings and profile; destructive actions are POST-only with CSRF tokens and confirmation prompts; sellers can't touch listings an admin removed.
- **Validation:** server-side checks on every form, price/quantity limits, real image-format checks (JPEG/PNG/WEBP, 3 MB), delivery fee by province.
- **Integrity:** database constraints (positive price and stock, order total = subtotal + fee, one main photo per listing), transactions with row locks, one-time checkout token against double submission.
- **Security:** `DEBUG` and secrets only from `.env` (DEBUG defaults to off), login lockout after 5 failed attempts, no-cache headers for logged-in pages, demo seeding disabled when DEBUG is off.
- **Photos** can be stored in Supabase Storage (see below) instead of the local `media/` folder.

Data model (follows the SDD ERD): `users` → `listings` → `listing_images`; `categories` → `listings`; `users` → `addresses`; `users` → `orders` → `order_items` → `listings`.

## Setup
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                  # then edit DB credentials
python manage.py makemigrations accounts listings orders
python manage.py migrate
python manage.py seed_demo                            # test accounts + clothing categories
python manage.py runserver
```
- **Local PostgreSQL:** run `createdb wornworth`, then fill the `DB_*` values in `.env`.
- **Supabase:** copy the connection string from Project Settings → Database into `DATABASE_URL` in `.env` (keep `?sslmode=require`).
- **Photos in Supabase Storage (optional):** in Supabase open Storage → create a **public** bucket (e.g. `wornworth-media`) → Storage settings → S3 connection → create access keys. Put the `SUPABASE_*` values from `.env.example` in `.env`. Leave them blank to keep photos in `media/`.

## Running the tests
```bash
python manage.py test                 # whole suite
python manage.py test orders          # one app
python manage.py test orders.tests.OrderTests.test_duplicate_submission_creates_one_order   # one test
```
Django creates a temporary `test_...` database. Supabase may refuse that, so for tests you can point at a local PostgreSQL by adding to `.env`:
```
TEST_DATABASE_URL=postgresql://postgres:<password>@127.0.0.1:5432/postgres
```
(`python manage.py test` uses it automatically; normal runs still use `DATABASE_URL`.) Tests use temporary media folders and never write to Supabase Storage.

After pulling PD3, run `pip install -r requirements.txt`, then `python manage.py makemigrations` and `python manage.py migrate` to add the new database constraints.

To see the custom 404/500 pages locally, set `DJANGO_DEBUG=False` in `.env` and restart.

## Test accounts (created by `seed_demo`, password `WornWorth#2026`)
| Role | Email |
|------|-------|
| Admin | admin@wornworth.test |
| Seller | seller@wornworth.test, seller2@wornworth.test |
| Buyer | buyer@wornworth.test, buyer2@wornworth.test |

Try it: log in as the seller → New listing (add a photo, Publish) → log in as the buyer → Browse → Buy → log in as the seller → confirm and ship → buyer confirms receipt.

## URLs
| Area | Path |
|------|------|
| Buyer | `/browse/`, `/listings/<id>/`, `/checkout/<listing_id>/`, `/orders/` |
| Seller | `/seller/listings/`, `/seller/listings/new/`, `/seller/listings/<id>/edit/`, `/orders/` |
| Admin | `/manage/listings/`, `/orders/`, `/dashboard/admin/` |

## Repository and branching
Repo name format `SystemName-Lastname-Firstname-Section`, public. `.env`, `venv/` and `__pycache__/` are git-ignored; `requirements.txt` is kept up to date. Branches: `main` (stable, PR only) ← `develop` ← `feature/*`. See `docs/GIT_WORKFLOW.md`.

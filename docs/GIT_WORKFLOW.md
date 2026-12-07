# Git workflow for Project Development 2

Rules: never commit directly to `main`. Feature branches come from `develop`. Merge by Pull Request on GitHub. **Do not delete merged feature branches.** Run `git status` before each push and confirm `.env` is not listed.

## 0. One-time setup (your PD1 code is already on main)
```bash
git checkout main && git pull
git checkout -b develop
git push -u origin develop
```
Copy the new PD2 files into the project folder, but do not commit them yet.

## 1. Feature branch 1: `feature/clothing-listings`
```bash
git checkout develop
git checkout -b feature/clothing-listings
```
Commit in small steps, for example:
```bash
git add wornworth/settings.py wornworth/urls.py requirements.txt
git commit -m "Register listings and orders apps and pin Django 5.1+"
git add listings/models.py listings/admin.py listings/apps.py listings/__init__.py listings/migrations/
git commit -m "Add Category, Listing and ListingImage models"
git add listings/forms.py
git commit -m "Add listing, photo upload and filter forms with validation"
git add listings/views.py listings/urls.py
git commit -m "Add seller listing CRUD, buyer browse and admin moderation views"
git add templates/listings templates/_pager.html templates/base.html static/css/styles.css
git commit -m "Add listing templates and role-based navigation"
git add listings/tests.py accounts/management
git commit -m "Add listing tests and seed_demo command"
git push -u origin feature/clothing-listings
```
Open a **Pull Request: `feature/clothing-listings` → `develop`**, review it, merge it.

## 2. Feature branch 2: `feature/order-checkout`
```bash
git checkout develop && git pull
git checkout -b feature/order-checkout
git add orders/models.py orders/admin.py orders/apps.py orders/__init__.py orders/migrations/
git commit -m "Add Address, Order and OrderItem models"
git add orders/services.py orders/forms.py
git commit -m "Add transactional order placement, cancellation and status services"
git add orders/views.py orders/urls.py
git commit -m "Add checkout, order list/detail and order action views"
git add templates/orders accounts/views.py templates/dashboards
git commit -m "Add order templates and show orders on role dashboards"
git add orders/tests.py
git commit -m "Add order and stock tests"
git push -u origin feature/order-checkout
```
Open a **PR: `feature/order-checkout` → `develop`** and merge it.

## 3. Docs branch (optional third branch/PR)
```bash
git checkout develop && git pull
git checkout -b feature/pd2-docs
git add README.md docs/
git commit -m "Update README with core feature and add PD2 completion report"
git push -u origin feature/pd2-docs
```
PR → `develop`, merge.

## 4. Release: `develop` → `main`
Open a **PR: `develop` → `main`**, merge it. Then `git checkout main && git pull`.

## Migrations
Run `python manage.py makemigrations accounts listings orders` and commit the generated `migrations/0001_initial.py` files with the models they belong to. If you generate them before the branch split, add each app's migration to its own branch's commit (orders' migration depends on listings').

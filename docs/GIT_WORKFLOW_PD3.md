# Git workflow for Project Development 3 (hardening)

Same rules as PD2: nothing goes straight to `main`; work branches start from `develop`; merge by Pull Request; **do not delete merged branches**. Run `git status` before every push and confirm `.env` is not listed.

## Branches (minimum 3 work branches, 3 PRs into develop, 1 PR develop to main)
```bash
git checkout develop && git pull
```

### 1. `fix/iss-01-photo-storage`  (PD2 issue: photos only in local media/)
```bash
git checkout -b fix/iss-01-photo-storage
git add requirements.txt .env.example wornworth/settings.py
git commit -m "Store uploaded photos in Supabase Storage when configured"
git add accounts/validators.py accounts/forms.py listings/forms.py
git commit -m "Validate image format and delete replaced profile photos"
git push -u origin fix/iss-01-photo-storage
```

### 2. `fix/iss-02-delivery-fee`  (PD2 issue: flat delivery fee)
```bash
git checkout develop && git checkout -b fix/iss-02-delivery-fee
git add orders/services.py templates/orders/checkout.html wornworth/settings.py
git commit -m "Calculate delivery fee by province and item count"
git push -u origin fix/iss-02-delivery-fee
```

### 3. `hardening/access-control`
```bash
git checkout develop && git checkout -b hardening/access-control
git add accounts/views.py accounts/middleware.py accounts/management listings/views.py
git commit -m "Add login lockout, no-cache headers and freeze removed listings"
git add wornworth/settings.py .env.example
git commit -m "Control DEBUG and secrets from .env and add secure cookie settings"
git push -u origin hardening/access-control
```

### 4. `hardening/validation-and-integrity`
```bash
git checkout develop && git checkout -b hardening/validation-and-integrity
git add listings/models.py orders/models.py orders/services.py orders/views.py templates/orders templates/base.html
git commit -m "Add DB constraints, one-time checkout token and safer order services"
git add templates/404.html templates/403.html templates/500.html static/css/styles.css
git commit -m "Add custom 404, 403 and 500 pages"
git push -u origin hardening/validation-and-integrity
```

### 5. `test/core-feature-tests`
```bash
git checkout develop && git checkout -b test/core-feature-tests
git add listings/tests.py orders/tests.py wornworth/test_hardening.py accounts/tests.py
git commit -m "Add hardening tests for listings, orders and security"
git push -u origin test/core-feature-tests
```

### 6. `docs/pd3-report` (optional)
```bash
git checkout develop && git checkout -b docs/pd3-report
git add README.md docs/
git commit -m "Document tests and hardening; add PD3 report"
git push -u origin docs/pd3-report
```

Open a **Pull Request into `develop`** for each branch and merge it. Do the model changes (branches 4) before generating migrations, then:
```bash
python manage.py makemigrations
git add */migrations/
git commit -m "Add migrations for PD3 constraints"
```
(commit the new `0002_*.py` files on the branch that owns those models, or on `hardening/validation-and-integrity`).

## Release
Open a **PR from `develop` into `main`** and merge it.

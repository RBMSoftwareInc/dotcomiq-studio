# dotComIQ Studio — Operator Runbook

Short guide for deploy, health checks, migrations, and troubleshooting.

---

## 1. Environment

- **Backend**: Python 3.8+, `pip install -r backend/requirements.txt`
- **Database**: PostgreSQL (see `DATABASE_URL` below)
- **Frontend**: Node 18+, `npm install` in `frontend/` and/or `frontend-svelte/`

### Required env (backend)

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:pass@host:5432/dbname` |
| `SECRET_KEY` | Session/signing secret (production) | Long random string |

### Optional env (backend)

| Variable | Description | Default |
|----------|-------------|---------|
| `ENFORCE_CMS_AUTH` | Enforce lock + role checks (X-User-Id, X-User-Role) | `false` |
| `REDIS_URL` | Redis for cache | — |
| `UPLOAD_FOLDER` | Upload directory | `static/uploads` |

Copy `backend/.env.example` to `backend/.env` and set values. Do not commit `.env`.

---

## 2. Running the apps

### Backend (Flask)

```bash
cd backend
# Optional: set env or use .env
export DATABASE_URL=postgresql://...
python -m flask run
# or
python app.py
```

Default: http://localhost:5000

### Frontend (Next.js)

```bash
cd frontend
npm run dev
```

Default: http://localhost:3000. Set `NEXT_PUBLIC_API_BASE` to backend URL if not same origin.

### Svelte replica

```bash
cd frontend-svelte
npm run dev
```

Default: http://localhost:5173

---

## 3. Health & readiness

- **Liveness**: `GET http://localhost:5000/health` — app is up.
- **Readiness**: `GET http://localhost:5000/ready` — DB is reachable (returns 503 if DB down).

Use these in Docker/Kubernetes liveness and readiness probes.

---

## 4. Database migrations (Flask-Migrate / Alembic)

When schema changes (new tables, columns):

```bash
cd backend
# One-time: create migrations folder
flask db init

# After model changes: generate migration
flask db migrate -m "Description of change"

# Apply migrations
flask db upgrade
```

Rollback one revision:

```bash
flask db downgrade
```

Migrations are stored in `backend/migrations/` (after `flask db init`). Commit migrations to version control.

---

## 5. API docs (Swagger)

With backend running and `flasgger` installed:

- **Swagger UI**: http://localhost:5000/apidocs

---

## 6. CMS project lifecycle (reminder)

1. **Create project** → status `draft`
2. **Add assets** (catalog/category/product/sku) to project
3. **Lock** assets when editing (optional; enforced when `ENFORCE_CMS_AUTH=true`)
4. **Submit for approval** → status `in_review`
5. **Approve** (requires approve permission when auth enforced) → status `approved`
6. **Publish project** → all catalog entities in project set to published; status `published`

Publish audit: `publishing.cms_audit_logs` (or `cms_audit_logs` in default schema) records who published what and when.

---

## 7. Troubleshooting

| Issue | Check |
|-------|--------|
| 503 on `/ready` | DB running? `DATABASE_URL` correct? Network/firewall? |
| 401/403 on CMS edit or publish | When `ENFORCE_CMS_AUTH=true`, send `X-User-Id` and `X-User-Role` (e.g. `publisher`, `admin`). |
| Lock errors | Unlock the entity in Projects → Locks, or use admin role. |
| Project cannot publish | When auth enforced, project status must be `approved` or `draft`. Submit → Approve first. |

---

## 8. Docker (reference)

See `docker-compose.yml` for Postgres (and optional services). Align `POSTGRES_*` and `DATABASE_URL` with your backend config. Run backend/frontend in containers or on host; point frontend to backend URL.

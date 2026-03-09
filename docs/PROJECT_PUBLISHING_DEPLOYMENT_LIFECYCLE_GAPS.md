# Project, Publishing & Deployment Lifecycle — What’s Left

This doc lists what is **already in place** vs what is **still missing** for project, publishing, and deployment lifecycles in dotComIQ Studio.

---

## 1. Project Lifecycle

### In place

| Capability | Where |
|------------|--------|
| Create / update / delete project | `project_routes`: create, update, delete |
| List projects, get project by id | GET fetchAll, GET fetch/<id> |
| Add catalog entity to project (catalog, category, product, sku) | POST fetch/<id>/assets (entity_type, entity_id) |
| Remove asset from project | DELETE fetch/<id>/assets/<asset_id> |
| List assets in project (with display_name, entity_type, entity_id, lock state) | GET fetch/<id>/assets |
| Lock asset in project | POST /lock (project_id, entity_type, entity_id) |
| Unlock asset (by lock_id or entity) | POST /unlock |
| List active locks for project | GET fetch/<id>/locks |
| Publish all catalog assets in project | POST fetch/<id>/publish |
| Project logs (list, add) | GET fetch/<id>/logs, POST update/<id>/logs |
| UI: Projects page with assets tab, locks tab, add/remove asset, lock/unlock, publish project | `frontend/app/cms/projects/page.tsx` |
| Catalog “Add to project” | Catalog Manager rows → Add to project → select project |

### Missing (project lifecycle)

| Gap | Description | Direction |
|-----|-------------|-----------|
| **Project status workflow** | Project has `status` (draft/active/archived) but no formal workflow (e.g. draft → in_review → approved → published). | Add status transitions and optional “Submit for review” / “Approve” actions. |
| **Submit for approval** | No “submit project for approval” step before publish; publish is immediate. | Add approval state and Approver role check before publish. |
| **Project-scoped edit enforcement** | Catalog edit/delete APIs do not check “user holds lock” or “asset is in project”; anyone can edit. | Enforce: edit/delete only if user holds lock (or is admin) and optionally asset is in a project. |
| **User/assignee on project** | `created_by` exists; no “assigned users” or “project members” list. | Optional: project_members table and UI to assign users to project. |
| **Project-level permissions** | No “can edit this project” / “can publish this project” checks. | Tie to RBAC (see below). |

---

## 2. Publishing Lifecycle

### In place

| Capability | Where |
|------------|--------|
| Draft vs published (catalog, category, product) | `status` (draft/published), `live_version` on entities |
| Publish single entity (catalog, category, product) | POST …/publish in cms_routes |
| Unpublish single entity | POST …/unpublish in cms_routes |
| Publish all assets in a project | POST projects/fetch/<id>/publish (sets status=published on each catalog/category/product) |
| UI: Publish/Unpublish buttons and status chip in Catalog Manager | `app/cms/page.tsx` |
| UI: “Publish project” button on Projects page | `app/cms/projects/page.tsx` |

### Missing (publishing lifecycle)

| Gap | Description | Direction |
|-----|-------------|-----------|
| **Approval step before publish** | Publish is immediate; no “pending approval” or Approver role. | Add optional approval workflow: submit → approver approves → then publish. |
| **Scheduled publish / unpublish** | No “publish at date/time” or “unpublish at date/time”. | Add schedule table or fields (e.g. `publish_at`, `unpublish_at`) and a job that applies them. |
| **Rollback (revert to previous live)** | No “revert to previous live version” after publish. | Use versioning: keep previous live_version id; add “Rollback” API that sets live_version back. |
| **Publish history / audit** | No log of “who published what when”. | Add audit log entries on publish/unpublish (or use existing audit table) and optional UI. |
| **Working vs live in UI** | No side-by-side or “preview working” vs “current live” in UI. | Optional: preview working version before publish; show “live” vs “draft” in catalog UI. |
| **SKU-level publish** | SKUs have no status; only catalog/category/product are published. | Optional: add status/live_version to SKU if you need SKU-level publish. |

---

## 3. Deployment Lifecycle

### In place

| Capability | Where |
|------------|--------|
| **App deployment** | Docker Compose for Postgres (and optionally services); Flask/Next.js run locally or in containers. | No formal “dev / stage / prod” promotion. |
| **Config** | Backend config object; frontend can use `NEXT_PUBLIC_API_BASE`. | No env-based dev/stage/prod distinction documented. |
| **Schedule fields in models** | `schedule_cron` on some feed/export models (not used for publish). | Not wired to publish/deploy. |

### Missing (deployment lifecycle)

| Gap | Description | Direction |
|-----|-------------|-----------|
| **Environments (dev / stage / prod)** | No notion of “environment” for content or app; single DB. | Option A: Separate DBs per environment and promote schema/data. Option B: Single DB with “environment” or “store” flag for content. |
| **Content promotion between environments** | No “promote from dev → stage → prod” for catalog/content. | Add export/import of project or catalog bundle, or replication, and run in each environment. |
| **Deployment pipeline (CI/CD)** | No GitHub Actions / GitLab CI / etc. for build, test, deploy. | Add pipeline: lint, test, build, deploy to dev/stage/prod. |
| **Operator / runbook** | PROJECT_UNDERSTANDING mentions “Operator guide for deploy/monitor”; not written. | Add short runbook: how to deploy, env vars, health checks, rollback. |
| **Health checks** | No `/health` or `/ready` endpoints. | Add GET /health (and optional /ready) for backend and searchengine; use in Docker/orchestration. |
| **Migrations** | Schema via SQL files; no versioned migrations. | Introduce Alembic (or similar) for backend and searchengine DB. |
| **Secrets & env** | SECRET_KEY and DB in code/docker-compose. | Use .env and secrets; document required vars. |

---

## 4. RBAC & ACL (relevant to project/publish)

### In place

| Capability | Where |
|------------|--------|
| Users and roles | `CMSUser`, `CMSUser.role` (single string) |
| Permission table | `CMSPermission` (user_id, scope_type, scope_id, permission) |
| Lock and project-asset linkage | Lock/unlock and project assets with entity_type/entity_id |

### Missing

| Gap | Description | Direction |
|-----|-------------|-----------|
| **Permission enforcement** | CMS and project APIs do not check CMSPermission or role. | Before create/update/delete/publish: resolve user (session/token) → role/permissions → allow/deny. |
| **Role matrix** | No defined “Editor can edit, Publisher can publish, Approver can approve”. | Define role → permission matrix and enforce in APIs. |
| **Asset ACL** | No per-asset (or per-folder) ACL. | Optional: ACL table (entity_type, entity_id, principal, permission, allow) and check after role. |
| **Auth in UI** | No login or protected routes in frontend. | Login page, session, protect /cms and /dashboard; pass identity to API. |

---

## 5. Summary Table

| Lifecycle area | In place | Missing (high level) |
|----------------|----------|----------------------|
| **Project** | CRUD, add/remove asset, lock/unlock, list locks, publish project, logs, UI | Status workflow, submit for approval, lock enforcement on edit, project members, project-level permissions |
| **Publishing** | Draft/published, publish/unpublish single + project, UI | Approval step, scheduled publish/unpublish, rollback, publish history, working vs live in UI |
| **Deployment** | Docker Compose, app run | Dev/stage/prod, content promotion, CI/CD, operator guide, health checks, migrations, secrets/env |
| **RBAC/ACL** | User, role, permission table, locks | Enforcement in APIs, role matrix, optional ACL, auth in UI |

---

## 6. Suggested order (if implementing next)

1. **Enforcement**: Lock check (and optional role check) on catalog/project edit and publish.
2. **Approval**: Optional “submit for approval” + “approve” for project publish.
3. **Publish audit**: Log who published what and when.
4. **Health + migrations + env**: Health endpoints, Alembic, .env/secrets (foundation for deployment).
5. **Environments + promotion**: Define dev/stage/prod and how content is promoted (export/import or replication).
6. **CI/CD + operator guide**: Pipeline and short runbook for deploy/monitor.

This document can be updated as you implement each piece.

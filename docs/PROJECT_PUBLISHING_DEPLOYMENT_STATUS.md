# Project, Publishing & Deployment — Done vs Not Done

Quick checklist: **what’s done** (UI + API + DB) vs **what’s not** for project, publishing, and deployment.

---

## 1. Project Lifecycle

| Capability | UI | API | DB | Notes |
|------------|----|----|----|--------|
| Create / update / delete project | ✅ | ✅ | ✅ | `CMSProject` |
| List projects, get project | ✅ | ✅ | ✅ | |
| Add asset to project (catalog/category/product/sku) | ✅ | ✅ | ✅ | `CMSProjectAsset` (entity_type, entity_id) |
| Remove asset from project | ✅ | ✅ | ✅ | |
| List assets (with display_name, lock state) | ✅ | ✅ | ✅ | |
| Lock asset | ✅ | ✅ | ✅ | `CMSLock`, `CMSProjectAsset.is_locked` |
| Unlock asset | ✅ | ✅ | ✅ | |
| List active locks | ✅ | ✅ | ✅ | |
| Submit for approval (draft → in_review) | ✅ | ✅ | ✅ | `CMSProject.status` |
| Approve (in_review → approved) | ✅ | ✅ | ✅ | `require_can_approve` when ENFORCE_CMS_AUTH |
| Publish project (all assets → published) | ✅ | ✅ | ✅ | `require_can_publish`; project status → published |
| Project logs (list, add) | ✅ | ✅ | ✅ | `CMSProjectLog` |
| Catalog “Add to project” | ✅ | — | — | Uses project API |
| **Project members / assignees** | ✅ | ✅ | ✅ | `CMSProjectMember`; Members tab + Add member |
| **Lock enforcement on catalog edit** | — | ✅* | — | *When `ENFORCE_CMS_AUTH=true`; needs auth UI to pass user |
| **Auth in UI (login, X-User-Id/Role)** | ✅ | ✅ | — | Login page, protected /cms routes, logout; API sends X-User-Id/Role |

**Summary — Project:** Core lifecycle (CRUD, assets, lock/unlock, submit, approve, publish, logs) is **done** in UI + API + DB. **Not done:** project members, auth in UI so enforcement can be used in production.

---

## 2. Publishing Lifecycle

| Capability | UI | API | DB | Notes |
|------------|----|----|----|--------|
| Draft vs published (catalog, category, product) | ✅ | ✅ | ✅ | `status`, `live_version` on entities |
| Publish single entity | ✅ | ✅ | ✅ | Catalog Manager buttons |
| Unpublish single entity | ✅ | ✅ | ✅ | |
| Publish all assets in project | ✅ | ✅ | ✅ | |
| Publish audit (who published what when) | — | ✅ | ✅ | `CMSAuditLog` via `cms/audit.py` |
| **Scheduled publish / unpublish** | ✅ | ✅ | ✅ | `CMSPublishSchedule`; Schedule button + list + Apply due; category/product endpoints |
| **Rollback (revert to previous live)** | ✅ | ✅ | — | Rollback API + UI for catalog, category, product |
| **Working vs live preview in UI** | ❌ | — | — | No side-by-side / preview |
| **SKU-level publish** | ❌ | ❌ | ❌ | Optional; SKU has no status |

**Summary — Publishing:** Single-entity and project publish/unpublish + audit are **done** in UI + API + DB. **Not done:** scheduled publish/unpublish, rollback, working vs live preview, SKU-level publish.

---

## 3. Deployment Lifecycle

| Capability | UI | API | DB | Notes |
|------------|----|----|----|--------|
| Health (liveness) | — | ✅ | — | `GET /health` |
| Readiness (DB check) | — | ✅ | — | `GET /ready` |
| Config from env | — | ✅ | — | `.env`, `config.py`, `.env.example` |
| Migrations (versioned schema) | — | ✅ | — | Flask-Migrate; run `flask db init` then migrate/upgrade |
| Operator runbook | — | — | — | `docs/OPERATOR_RUNBOOK.md` |
| **Environments (dev / stage / prod)** | — | — | — | Single DB; env via config (no content env flag) |
| **Content promotion (dev→stage→prod)** | ✅ | ✅ | — | Export project (GET /export) + Import project (POST /import); UI Export/Import buttons |
| **CI/CD pipeline** | ✅ | — | — | `.github/workflows/ci.yml`: frontend lint+build, backend install+check |

**Summary — Deployment:** Health, env-based config, migrations, and runbook are **done**. **Not done:** dev/stage/prod, content promotion, CI/CD.

---

## 4. RBAC & Enforcement (relevant to project/publish)

| Capability | UI | API | DB | Notes |
|------------|----|----|----|--------|
| Role matrix (viewer … admin) | — | ✅ | — | `cms/permissions.py` |
| Lock check on catalog edit/delete | — | ✅* | — | *When ENFORCE_CMS_AUTH |
| Publish permission check | — | ✅* | — | *When ENFORCE_CMS_AUTH |
| Approve permission check | — | ✅* | — | *When ENFORCE_CMS_AUTH |
| **Auth in UI (login → session / headers)** | ✅ | ✅ | — | Login page; request() sends X-User-Id/Role from localStorage user |
| **Per-asset ACL** | ❌ | ❌ | ❌ | Optional; not implemented |

**Summary — RBAC:** Permission and lock checks exist in API when `ENFORCE_CMS_AUTH=true`. **Not done:** auth in UI so those checks are used with real users; per-asset ACL.

---

## 5. Overall: Are We Completely Done?

| Area | Completely done? | What’s done | What’s not |
|------|------------------|-------------|------------|
| **Project** | **Core done** | Full lifecycle: CRUD, assets, lock/unlock, submit, approve, publish, logs — UI + API + DB | Project members; auth in UI for enforcement |
| **Publishing** | **Core done** | Single + project publish/unpublish, audit — UI + API + DB | Scheduled publish, rollback, working vs live UI, SKU publish |
| **Deployment** | **Foundation done** | Health, env, migrations, runbook | Environments, content promotion, CI/CD |
| **RBAC** | **API done** | Role matrix + lock/publish/approve checks (gated by ENFORCE_CMS_AUTH) | Auth in UI; optional ACL |

**Short answer:** We are **not** completely done with *everything* in project, publishing, and deployment. We **are** done with:

- **Project:** UI + API + DB for the full workflow (create → add assets → lock → submit → approve → publish + logs).
- **Publishing:** UI + API + DB for single-entity and project publish/unpublish and publish audit.
- **Deployment:** API + docs for health, env, migrations, and operator runbook (no new DB).

**Still missing for “complete”:**

- **Auth in UI** (login, protected routes, pass user to API so ENFORCE_CMS_AUTH is usable).
- **Asset upload** (API + UI for images/assets on product/SKU).
- **Scheduled publish/unpublish** (and job).
- **Rollback** (revert to previous live version).
- **Environments + content promotion** (dev/stage/prod, export/import).
- **CI/CD** (pipeline for build/test/deploy).
- **Project members** (optional).
- **Working vs live preview** (optional).

**Implemented:** Auth in UI, asset upload, scheduled publish, rollback, content promotion (export/import), CI/CD, project members.

So: **core project + publishing + deployment foundation = done (UI + API + DB where applicable).** The rest above is what’s left for “completely” done.

# CMS Missing Pieces — Identification & Implementation Order

This document lists the **missing pieces for a genuine CMS** in dotComIQ Studio and the order in which they are implemented.

---

## Identified Gaps

| # | Piece | Current state | Target |
|---|--------|----------------|--------|
| 1 | **API client (frontend)** | `frontend/lib/api.ts` empty | Base URL from env, fetch wrapper, error handling, optional types |
| 2 | **Catalog CRUD APIs (backend)** | cms_routes: GET list only for catalogs, categories, products, SKUs, images | GET by id; POST create; PUT update; DELETE for each level |
| 3 | **CMS Catalog UI (frontend)** | No UI for catalog management | List catalogs → categories → products → SKUs; create/edit forms (React) |
| 4 | **Layout & Stores UI** | Layout/storefront APIs exist; no UI | List stores, list layouts by store; link from dashboard/arena |
| 5 | **Auth in UI** | Backend WebAuthn/session; no login or protected routes | Login page (password + optional WebAuthn), protect /cms and /dashboard |
| 6 | **Projects UI** | project_routes CRUD exist; no UI | List/create projects; optionally scope catalog by project |
| 7 | **Asset/Image upload** | CMSImage model; no upload API | POST upload image, attach to product/SKU; use in catalog UI |
| 8 | **Publish/draft workflow** | Models have status, is_head, live_version | API to "publish" (e.g. set live); optional UI toggle |

---

## Implementation Order

1. **Piece 1: API client** — Foundation for all UI; quick win.
2. **Piece 2: Catalog CRUD APIs** — Backend must support create/update/delete before UI can persist.
3. **Piece 3: CMS Catalog UI** — List + drill-down + create/edit for catalog → category → product → SKU (React).
4. **Piece 4: Layout/Stores UI** — List stores, layouts; entry point from dashboard.
5. **Piece 5: Auth in UI** — Login, protected routes (can follow after core CMS works).
6. **Piece 6: Projects UI** — List/create projects; optional catalog scoping.
7. **Piece 7: Asset upload** — Upload API + use in product/SKU forms.
8. **Piece 8: Publish workflow** — API + optional UI.

---

## Status

- [x] Piece 1: API client (`frontend/lib/api.ts` + `cmsApi`)
- [x] Piece 2: Catalog CRUD APIs (GET by id, POST, PUT, DELETE for catalog, category, product, SKU in `backend/cms/cms_routes.py`)
- [x] Piece 3: CMS Catalog UI (React `app/cms/page.tsx` — list, drill-down, create/edit/delete; sidebar "CMS" → Catalog Manager → `/cms`)
- [x] Piece 4: Layout/Stores UI (`app/cms/layout/page.tsx` — list stores, list layouts by store; sidebar "Stores & Layouts" → `/cms/layout`)
- [ ] Piece 5: Auth in UI
- [x] Piece 6: Projects UI (`app/cms/projects/page.tsx` — list, create, edit, delete, detail with assets & logs, add log; sidebar "Projects" → `/cms/projects`)
- [ ] Piece 7: Asset upload
- [x] Piece 8: Publish workflow (backend: publish/unpublish for catalog, category, product; UI: Publish/Unpublish buttons + status chip in Catalog Manager)

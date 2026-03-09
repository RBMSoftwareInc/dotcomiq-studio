# CMS: React/Next.js → Svelte Mapping

This document lists all CMS-related content in the **old React/Next.js app** (`frontend/`) and where it lives (or is missing) in the **Svelte app** (`frontend-svelte/`), so you can delete the React CMS and continue with Svelte only.

---

## 1. Routes & Pages

| React/Next.js (frontend/app) | Svelte (frontend-svelte/src/routes) | Status |
|------------------------------|--------------------------------------|--------|
| **`/login`** → `app/login/page.tsx` | **`/cms/login`** → `cms/login/+page.svelte` | ✅ Ported. Email/password, setAuthUser, redirect. |
| **`/cms`** (layout wrapper) → `app/cms/layout.tsx` | **`/cms`** → `cms/+layout.svelte` | ✅ Ported. No auth redirect (browse without login). |
| **`/cms`** (home) → `app/cms/page.tsx` | **`/cms`** (home) → `cms/+page.svelte` | ✅ Ported. Welcome text; Svelte is simpler. |
| **Catalog Manager** → `app/cms/page.tsx` | **`/cms/catalog`** → `cms/catalog/+page.svelte` | ✅ Ported. Full drill-down CRUD, publish/rollback, schedule, add to project, product images. |
| **Asset browse** (inside Catalog in React) | **`/cms/contentiq/asset-browser`** → `cms/contentiq/asset-browser/+page.svelte` | ✅ Ported. Stores → catalogs → categories → products (read-only browse). |
| **Projects** → `app/cms/projects/page.tsx` | **`/cms/projects`** → `cms/projects/+page.svelte` | ✅ Ported. Tabs (Assets, Locks, Members, Logs), add/remove assets, lock/unlock, members, submit/approve, export/import. |
| **Stores & Layouts** → `app/cms/layout/page.tsx` | **`/cms/layout`** → `cms/layout/+page.svelte` | ✅ Ported. layoutApi in cmsApi.js; lists stores and layouts by store. |

---

## 2. Feature Comparison

### 2.1 Login

| Feature | React | Svelte |
|--------|--------|--------|
| Path | `/login` | `/cms/login` |
| Email/password | ✅ | ✅ |
| setAuthUser / localStorage | ✅ | ✅ |
| Redirect after login | ✅ to `/cms` or returnTo | ✅ to `/cms` or returnTo |
| Auth guard (redirect if not logged in) | Disabled (browse without login) | Disabled |

**Verdict:** Functionally ported. Use **`/cms/login`** in Svelte.

---

### 2.2 Catalog Manager

| Feature | React `app/cms/page.tsx` | Svelte |
|--------|---------------------------|--------|
| List catalogs | ✅ | ✅ `cms/catalog/+page.svelte` |
| Drill-down Catalogs → Categories → Products → SKUs | ✅ Full CRUD, breadcrumbs | ✅ Full CRUD, breadcrumbs in `cms/catalog/+page.svelte` |
| CRUD (create/edit/delete) catalog, category, product, SKU | ✅ | ✅ |
| Publish / Unpublish / Rollback | ✅ | ✅ |
| Schedule publish (dialog + list + Apply due) | ✅ | ✅ |
| Add to project | ✅ | ✅ |
| Product images (upload & link) | ✅ | ✅ (dialog in catalog page) |

**Verdict:** Svelte **fully ported**. Use **`/cms/catalog`** for the full Catalog Manager.

---

### 2.3 Projects

| Feature | React `app/cms/projects/page.tsx` | Svelte `cms/projects/+page.svelte` |
|--------|------------------------------------|------------------------------------|
| List projects | ✅ | ✅ |
| Create / Delete project | ✅ | ✅ |
| Select project → view assets | ✅ | ✅ |
| Add/remove assets | ✅ | ✅ |
| Lock / Unlock assets | ✅ | ✅ |
| Tabs: Assets, Locks, Members, Logs | ✅ | ✅ |
| Members (list, add, remove) | ✅ | ✅ |
| Submit for approval / Approve | ✅ | ✅ |
| Publish project | ✅ | ✅ |
| Export project (download JSON) | ✅ | ✅ |
| Import project (upload JSON) | ✅ | ✅ |

**Verdict:** Svelte **fully ported**. Use **`/cms/projects`** for full project management.

---

### 2.4 Stores & Layouts (Layout API)

| Feature | React `app/cms/layout/page.tsx` | Svelte |
|--------|----------------------------------|--------|
| List stores (`layoutApi.stores()`) | ✅ | ✅ in `cmsApi.js` + `cms/layout/+page.svelte` |
| List layouts by store (`layoutApi.layoutsByStore(storeId)`) | ✅ | ✅ |
| Dedicated “Stores & Layouts” page | ✅ | ✅ `/cms/layout` |

**Verdict:** Svelte **fully ported**. Use **`/cms/layout`** for stores and layouts.

---

### 2.5 Shared CMS API & Auth

| Feature | React `frontend/lib/api.ts` | Svelte `frontend-svelte/src/lib/cms/cmsApi.js` |
|--------|-----------------------------|-----------------------------------------------|
| Auth: getAuthUser, setAuthUser, clearAuthUser | ✅ | ✅ |
| Auth: login (email/password) | ✅ | ✅ |
| X-User-Id / X-User-Role on requests | ✅ | ✅ |
| Catalog CRUD, publish, rollback, schedule | ✅ cmsApi | ✅ catalogApi |
| Scheduled list + apply | ✅ scheduledApi | ✅ scheduledApi |
| Projects (list, get, create, update, delete, assets, lock, unlock, members, logs, export, import) | ✅ projectApi | ✅ projectApi |
| Asset upload (file) | ✅ uploadAsset | ✅ uploadAsset |
| Product images (get, add) | ✅ cmsApi | ✅ catalogApi |
| **Layout: stores, layouts by store** | ✅ layoutApi | ✅ layoutApi in cmsApi.js |

**Verdict:** All CMS APIs used by React are available in Svelte `cmsApi.js`.

---

## 3. What You Can Delete (React) and Keep (Svelte)

### Safe to delete in `frontend/` (React) if you use Svelte only

- **`app/login/page.tsx`** — login lives at `/cms/login` in Svelte.
- **`app/cms/layout.tsx`** — CMS layout wrapper; Svelte has `cms/+layout.svelte`.
- **`app/cms/page.tsx`** — full Catalog Manager; Svelte has `/cms/catalog` (list + scheduled) + asset-browser (browse).
- **`app/cms/projects/page.tsx`** — projects; Svelte has `/cms/projects` (list, create, delete, assets view, publish, export/import).
- **`app/cms/layout/page.tsx`** — Stores & Layouts; only add to Svelte if you need this (see below).
- **`components/CMSAuthGuard.tsx`** — auth guard; Svelte uses `cms/+layout.svelte` (auth currently disabled).

### Keep in React only if you still use it

- Anything under **`frontend/fe-original/`** — separate reference copy; not the “current” app. Delete when you no longer need the reference.
- Rest of **`frontend/`** (dashboard, arena, etc.) — keep only if you still run the Next.js app for non-CMS routes.

### Svelte CMS entry points (use these after removing React CMS)

- Login: **`/cms/login`**
- CMS home: **`/cms`**
- Catalog (list + scheduled): **`/cms/catalog`**
- Asset browser (stores → catalogs → products): **`/cms/contentiq/asset-browser`**
- Projects: **`/cms/projects`**
- Deployments: **`/cms/deployments`**
- Store-Front: **`/cms/store-frontiq`** and sub-routes
- Other sections: **`/cms/&lt;section&gt;`** (e.g. content, feeds-in, audit) → `cms/[...section]/+page.svelte` (placeholder).

---

## 4. Gaps to Close (Optional) Before Deleting React

**All gaps are closed.** Svelte now has:

1. **Stores & Layouts** — `layoutApi` in `cmsApi.js` and **`cms/layout/+page.svelte`** listing stores and layouts by store.
2. **Full Catalog Manager** — **`cms/catalog/+page.svelte`** with drill-down CRUD, publish/rollback, schedule, add to project, and product images.
3. **Full Projects** — **`cms/projects/+page.svelte`** with tabs (Assets, Locks, Members, Logs), add/remove assets, lock/unlock, members, logs, submit/approve.

---

## 5. Summary

| Area | React | Svelte | Action |
|------|--------|--------|--------|
| Login | `/login` | `/cms/login` | Use Svelte; delete React login. |
| CMS shell | `app/cms/layout.tsx` | `cms/+layout.svelte` | Use Svelte; delete React CMS layout. |
| Catalog (full CRUD + publish + schedule + add to project + images) | `app/cms/page.tsx` | `cms/catalog` | ✅ Full parity; use Svelte. |
| Projects (full: assets, locks, members, logs, export/import) | `app/cms/projects/page.tsx` | `cms/projects` | ✅ Full parity; use Svelte. |
| Stores & Layouts | `app/cms/layout/page.tsx` | `cms/layout` | ✅ Full parity; use Svelte. |
| API & auth | `lib/api.ts` | `lib/cms/cmsApi.js` | ✅ All CMS APIs in Svelte. |

You can **delete the React CMS** (login + `app/cms/*` + `CMSAuthGuard`) and **run CMS from Svelte only**; all features are ported.

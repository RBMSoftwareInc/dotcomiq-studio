# dotComIQ Studio — Svelte UI (Lightweight Replica)

Lightweight frontend replica of the React (Next.js) app. Same flows and REST APIs, smaller bundle.

**Stack**: SvelteKit 2 + Tailwind 3 (no MUI/Chakra).  
**Port**: 5173 (React app stays on 3000).

## Origins

This UI mirrors the **ATG BCC + Endeca**–inspired control-center experience. The backend is shared: **REST + BFF** design; both UIs call the same Flask APIs.

## Quick start

```bash
cd frontend-svelte
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). Ensure backend runs on port 5000.

## API base URL

- **Dev**: Vite proxy forwards `/api` to `http://localhost:5000`. No `VITE_API_BASE` needed.
- **Prod**: Set `VITE_API_BASE` (e.g. `https://api.example.com`) so requests use the real backend.

## Routes (match React app)

| Route | Description |
|-------|-------------|
| `/` | Redirects to `/dashboard` (no setup wizard) |
| `/dashboard` | Journey choice modal → Conventional or Ask Gene |
| `/dashboard/conventional` | Classic mode landing + link to Arena |
| `/dashboard/ask-gene` | AI mode landing + link to Arena |
| `/arena` | Main layout: header, category tabs, sidebar |
| **CMS** | |
| `/cms/login` | **CMS login** (email/password; required for `/cms/*` except login) |
| `/cms` | CMS home (after login) |
| `/cms/catalog` | Catalog list + scheduled publish (Apply due) |
| `/cms/projects` | Projects: list, create, export/import, publish (real API) |
| `/cms/contentiq/asset-browser` | Asset Explorer (stores → catalogs → categories → products) |
| `/cms/deployments` | Deployment manager |
| `/cms/store-frontiq/*` | Store-Front configurator, layout studio, etc. |

## Project, publishing & deployment (in this app)

- **Auth**: Login at `/cms/login`; user stored in localStorage; requests send `X-User-Id` and `X-User-Role`; protected `/cms/*` redirect to login when not authenticated.
- **Projects**: Real API — list, create, delete, view assets; **Export** (download JSON), **Import** (upload export file) for content promotion.
- **Catalog**: Catalog list and scheduled publish (list + “Apply due now”) from API.
- **CI/CD**: Repo root `.github/workflows/ci.yml` runs frontend lint+build and backend check.

## What’s replicated

- Header (logo, typewriter line)
- Footer (About / For You / Follow)
- Sidebar (same nav sections and items)
- Arena: category tabs, sidebar
- Dashboard modal (Conventional vs Ask Gene)
- CMS: login, catalog, projects (with export/import), asset browser, deployments, store-frontiq

## Compared to React app

- **Smaller bundle**: No React, Next.js, MUI, Chakra, Framer Motion.
- **Same APIs**: CMS auth, catalog, projects (export/import), scheduled publish, asset upload; setup save when used.
- **Same UX intent**: ATG BCC / Endeca–style control center; CMS project lifecycle and deployment features aligned with React app.

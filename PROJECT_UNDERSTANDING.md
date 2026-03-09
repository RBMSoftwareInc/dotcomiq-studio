# dotComIQ Studio — Project Understanding & Product Roadmap

This document captures how the project is designed, architected, and what it takes to evolve it into a **product-grade, dynamic CMS** in the eCommerce/AI space.

---

## 0. Origins & Pre-Context

- **Inspiration**: The project was started with the base of **ATG BCC** (Oracle Commerce / Web Commerce Business Control Center) and **Endeca** (search + workbench). The look, feel, and core functionality mimic that stack — control-center style UI, catalog/content management, and search/workbench workflows.
- **Architecture choice**: **REST + BFF** (Backend for Frontend) design — backends expose REST APIs; the frontend(s) consume them (optionally with a BFF layer for aggregation or auth).
- **Dual frontend**: React (Next.js + MUI/Chakra) is the current UI; a **lighter replica** exists in **SvelteKit + Tailwind** (`frontend-svelte/`) for the same flows and APIs, to avoid React’s bundle size and complexity where a slimmer stack is preferred. Run: `cd frontend-svelte && npm install && npm run dev` (port **5173**); ensure backend is on 5000.

---

## 1. How the Project Is Designed & Architected

### 1.1 High-Level Architecture

The system is a **multi-service, API-first** stack:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  FRONTEND (dual)  │  Next.js 14 (port 3000)  │  SvelteKit (port 5173) replica  │
│  MUI + Chakra + Tailwind  │  vs  │  Tailwind-only, same REST APIs & flows     │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                    HTTP (fetch to localhost:5000 / 5001)
                                      │
┌─────────────────────────────────────┼─────────────────────────────────────┐
│                    BACKEND (Flask)   │   SEARCH ENGINE (Flask)               │
│  Port 5000  │  CMS + setup, search   │   Port 5001  │  SearchIQ, AI/FAISS   │
│  • CMS (catalogs, layout, auth)      │   • Search, facets, voice, rerank     │
│  • Setup, dynamic pricing, order     │   • Ingestion, variant grouping, etc.  │
└─────────────────────────────────────┼───────────────────────────────────────┘
                                      │
┌─────────────────────────────────────┴───────────────────────────────────────┐
│  Postgres (5432)  │  Redis (6379)  │  Shared DB: publishing schema + app DB  │
└─────────────────────────────────────────────────────────────────────────────┘
```

- **Frontend**: **Primary**: Next.js 14 App Router, MUI/Chakra/Tailwind. **Replica**: SvelteKit + Tailwind (`frontend-svelte/`, port 5173) — same flows and REST APIs, lighter bundle. Both offer “Conventional” vs “AI (Ask Gene)” journey; sidebar lists features; all items show “Coming soon” (ETA/Variant/VSS/Fraud demo pages removed; focus is CMS).
- **Backend**: Flask app factory, blueprints per domain (CMS, setup, dynamic pricing, order, smart search, etc.), SQLAlchemy + Postgres, optional Redis cache. CMS lives under `/api/v1/cms/*` (catalogs, layout, auth, storefront config, projects).
- **Search Engine**: Separate Flask app (SearchIQ). Pluggable engines: **AI (FAISS + sentence-transformers)**, Algolia-style, Elastic. Supports search, facets, voice (Whisper → text → FAISS), reranker training, ingestion dashboards (Streamlit/Gradio), variant APIs.

### 1.2 Data & Domain Model

- **Publishing schema (Postgres)**  
  - **Catalog hierarchy**: `CMSCatalog` → `CMSCategory` → `CMSProduct` → `CMSSku`, `CMSImage`, `CMSPricing`, `CMSPromotion`.  
  - **Versioning**: `version_id`, `live_version`, `working_version`, `is_head`, `parent_version_id` on catalog entities (head-based versioning).  
  - **Layout**: `Store` ↔ `Layout` ↔ `Fragment` ↔ `DataWidget`, `PageType`; `StorefrontConfig` for theme/layout/cart/checkout/SEO.  
  - **CMS core**: `CMSUser`, `CMSUserSession`, `CMSContent`, `CMSVersion`, `CMSAsset`, `CMSProject`, feeds, audit, WebAuthn (Fido2), etc.

- **Backend app DB**  
  - Order/placement, setup config, catalog/search-related data, etc.

- **Search engine**  
  - Uses same Postgres (e.g. `publishing.skus`) + FAISS indices + metadata JSON; store-specific engine config (ai/algolia/elastic).

### 1.3 API Design

- **Backend**: REST under `/api/v1/<domain>` (e.g. `/api/v1/cms/catalogs`, `/api/v1/setup/save`, `/api/v1/dynamic-price`, `/api/v1/order`). JSON in/out.  
- **Search engine**: REST under `/api/v1/search/*`, `/api/v1/variant`, `/api/v1/logger`, `/api/v1/console`, `/api/v1/dashboard`; Swagger for search APIs.  
- **Frontend**: Hardcoded `http://localhost:5000` (and 5001 where used) in fetch calls; no shared API client layer yet (`lib/api.ts` is empty).

---

## 2. Design Patterns in Use

| Pattern | Where it appears |
|--------|-------------------|
| **Application factory** | `create_app()` in both Flask apps (backend + searchengine). |
| **Blueprint (modular routes)** | Backend: cms_*, setup, order, dynamic_price, smart_search. Searcher: search_router, variant_router (catalog grouping), dashboard, console. |
| **Repository / data access** | Implicit: routes talk to SQLAlchemy models and `db.session` (and raw `psycopg2` in some search code) rather than a dedicated service layer. |
| **Strategy (pluggable engines)** | Search: `get_search_engine_for_store(store_id)` → ai / algolia / elastic; same search API, different implementation. |
| **Versioned content / head-based** | Catalog entities use `is_head`, version fields, and optional `parent_version_id` for draft/live workflows. |
| **Dynamic attributes (EAV-like)** | `dynamic_attributes` JSONB on catalog, category, product, SKU, image, pricing, promotion — extensible without schema change. |
| **Provider (frontend)** | `MUIProvider`, `ThemeRegistry` wrap the app for theme/context. |
| **Composition over inheritance** | Frontend: reusable forms (GenericForm, GenericResult, AskGene), layout (MainLayout, AskGeneLayout), step-based SetupWizard. |

**Not (yet) strongly applied**:  
- Clear **service layer** between routes and DB (logic sometimes in routes).  
- **DTOs / API contracts** (typed request/response models).  
- **Dependency injection** (e.g. for DB, cache, search client).  
- **CQRS / event sourcing** (audit and events exist as tables, not as first-class event pipeline).

---

## 3. Is This a Potential Product?

**Yes, it has product potential**, especially as:

- An **eCommerce-focused CMS** with catalog + layout + storefront config + multi-tenant (store) awareness.  
- A **CMS-first product** with SearchIQ (search, facets, voice, AI/vector) and a path to “Ask Gene” as an AI assistant.  
- A **differentiator**: CMS + SearchIQ in one stack (catalog, layout, search).

To become a **top-notch, product-grade** CMS in the “CMS race”, it needs:  
- Clear **positioning** (e.g. “AI-first CMS for commerce” or “Commerce CMS with built-in Search & AI”).  
- **Completeness** of core CMS (content types, workflows, multi-site, permissions).  
- **Reliability, security, observability** (see gaps below).  
- **UX** that ties Ask Gene and all AI features into a coherent story.

---

## 4. Gaps to Reach Product-Grade CMS

- **Unified API client** in frontend (env-based base URL, error handling, types).  
- **Auth flow** end-to-end: WebAuthn + session in UI, protected routes, role-based access.  
- **Tests**: no `test_*` found; need unit + integration for API and critical paths.  
- **Config/secrets**: no `.env` pattern; `SECRET_KEY` and DB URLs in code/docker-compose; need env-based config and secrets management.  
- **Docker**: `docker-compose` references `POSTGRES_USER: rbmsoft`, `POSTGRES_DB: ai_` while backend uses `DATABASE_URL` with `comiq_db` / `ai_playground` — align DB name and credentials.  
- **Idempotent migrations**: schema is SQL files; move to Alembic (or similar) for versioned migrations.  
- **Observability**: structured logging, metrics, tracing (e.g. OpenTelemetry) not present.  
- **Rate limiting, validation**: request validation (e.g. Pydantic) and rate limiting for public/search APIs.  
- **Ask Gene**: currently mock/knowledge-base; needs real LLM integration and context from catalog/session.

---

## 5. Incomplete or Stub Features (Current State)

- **Ask Gene**: UI exists; logic is mock (keyword → canned answers). No LLM, no catalog/session context.  
- **Frontend `lib/api.ts`**: empty; no shared HTTP client or API types.  
- **Sidebar vs MainLayout**: Sidebar lists many items (Smart Search, Bundle, Delay, Inventory, Personalization, Chat, Voice, Dynamic Pricing, Coupon, Churn, Segmentation, Email Subject, Categorization, Sentiment, Descriptions, Background Remover, Upscaler, Try-On, Quiz, Spin, Forecast, Timing, A/B Test). All show “Coming soon” (ETA/Variant/VSS/Fraud demo pages removed; focus is CMS).  
- **Dashboard**: After “Conventional” vs “AI” choice, only short text; no deep navigation or persistent mode.  
- **Search from frontend**: No UI calling SearchIQ (search, facets, voice, rerank); backend/smart_search and searchengine are used from other flows or directly.  
- **CMS UI**: No visible frontend for catalog CRUD, layout designer, or storefront config (APIs exist).  
- **(Removed)** ETA, Variant, VSS, Fraud demo routes and UI — not part of core CMS; backend routes and frontend pages deleted.  
- **Smart search**: References legacy `catalog_models` (Catalog, Category, Product, SKU) and fine-tune/ranker training; needs alignment with `cms_catalog_models` and publishing schema.  
- **Order placement**: Blueprint registered; not inspected in this analysis — confirm if used by frontend.  
- **Dynamic pricing**: Blueprint registered; frontend not wired.  
- **Setup wizard**: Saves to `/api/v1/setup/save` and loads userinfo; other steps (goals, location, product size, etc.) need to be backed by persistence and used downstream.  
- **Tests**: None found in repo.  
- **Docs**: No root README; backend README empty.

---

## 6. Phase-by-Phase Important Features (Roadmap)

### Phase 1 — Foundation (product-grade base)

- **Environment & config**: `.env` for all services; single source for `DATABASE_URL`, `REDIS_URL`, `SECRET_KEY`, frontend `NEXT_PUBLIC_API_URL`.  
- **Docker**: Fix Postgres user/db name and align with backend/searchengine `DATABASE_URL`.  
- **API client**: Implement `lib/api.ts` (base URL from env, fetch wrapper, errors, optional types).  
- **Migrations**: Introduce Alembic (or equivalent) for backend and searchengine DB changes.  
- **Health checks**: `/health` (and optionally `/ready`) for backend and searchengine; use in Docker/orchestration.  
- **Minimal tests**: Smoke tests for main blueprints (e.g. CMS catalogs, setup save, search) and one E2E for login + one CMS read.

### Phase 2 — Core CMS & Auth

- **CMS catalog UI**: List/create/edit catalogs, categories, products, SKUs (and images) using existing CMS APIs.  
- **Layout/storefront UI**: List/edit layouts and storefront config (theme, etc.) using layout and storefront config APIs.  
- **Auth in UI**: Login (password + optional WebAuthn), session cookie, redirect to dashboard; protect `/dashboard/*` and CMS routes.  
- **Roles & permissions**: Enforce `CMSPermission` (and roles) on CMS and search APIs; document permission model.  
- **Multi-tenancy**: Ensure all CMS/search operations are scoped by store/project where applicable.

### Phase 3 — Search & Discovery (unified experience)

- **Search UI**: One search page that calls SearchIQ (text + filters + facets); switch store/catalog in UI.  
- **Voice search**: Button + recording → SearchIQ voice API → display results.  
- **Suggestions & rerank**: Typeahead from SearchIQ; optional “rerank” toggle for results.  
- **Backend alignment**: Point smart_search and any catalog reads at `publishing` schema and CMS catalog models; deprecate or adapt legacy catalog_models.

### Phase 4 — Ask Gene & AI Assistance

- **LLM integration**: Connect Ask Gene to an LLM (e.g. OpenAI, Claude, or open-source) with a safe prompt + context.  
- **Context**: Inject current page, selected catalog/product, and (anonymized) session into context so Gene can answer about catalog, search, etc.
- **Tool use**: Let Gene call internal APIs (search, catalog lookup) via function/tool calling.
- **Safety & cost**: Guardrails, PII stripping, rate limits, and usage/cost controls.

### Phase 5 — AI Feature Completeness & Ops

- **Dynamic pricing UI**: Page that calls dynamic pricing API and shows recommendations.  
- **Order placement**: If in scope, wire order flow to backend and show confirmation.  
- **More demos**: Implement at least one of: Delay forecast, Inventory reorder, Churn, Segmentation, or Email subject line — backed by API and linked from sidebar.  
- **Observability**: Structured logs (JSON), metrics (e.g. request count, latency per route), and optional tracing.

### Phase 6 — Scale, Security & Polish

- **Caching**: Use Redis for hot paths (e.g. catalog by id, layout by store).  
- **Rate limiting**: Per-IP and per-user on public and AI endpoints.  
- **Security review**: HTTPS, secure cookies, CSP, dependency audit, no secrets in code.  
- **Documentation**: Root README (architecture, quick start, env vars), API docs (OpenAPI from Flask + link from frontend), and a short “Operator” guide for deploy/monitor.  
- **Performance**: Indexing and search SLAs; lazy load and pagination in CMS UI; optional CDN for assets.

---

## 7. AI Inclusion & Help (Summary)

- **Already in place**: SearchIQ AI (FAISS + sentence-transformers), voice (Whisper), reranker (learning pipeline), layout/storefront config (rule-based), searchengine variant grouping (catalog).
- **Ask Gene**: Should become the main “AI assistant” — LLM + context + tool use (search, catalog, etc.).
- **To add**:  
  - **LLM for content**: Title/description generation, subject lines, summarization (e.g. from CMSAsset/CMSAIPrompt).  
  - **Structured AI**: Auto-categorization, sentiment, recommendations using existing or new models.  
  - **Safety & ops**: PII filters, prompt templates, usage limits, and monitoring for all AI calls.

---

## 8. Quick Reference

| Area | Status | Next steps |
|------|--------|------------|
| Architecture | Multi-service, API-first | Add API client, align Docker/DB, health checks |
| Design patterns | Factory, Blueprints, Strategy (search), versioning, JSONB | Add service layer, DTOs, DI where it helps |
| CMS core | Strong model (catalog, layout, auth, projects) | CMS UI, auth in UI, permissions |
| Search | SearchIQ with AI/Algolia/Elastic, voice, rerank | Search UI, align catalog source, tests |
| Ask Gene | Mock only | LLM + context + tools, safety |
| Tests | None | Phase 1 smoke + 1 E2E, then expand |
| Docs | Sparse | Root README, OpenAPI, operator guide |

This understanding and roadmap should give you a single place to reason about design, architecture, and how to turn dotComIQ Studio into a top-notch, product-grade dynamic CMS with a clear AI story.

---

## Appendix A — Checklist: Incomplete Features (Quick List)

- [ ] **Ask Gene** — Real LLM + context + tool use (currently mock)
- [ ] **Frontend API layer** — `lib/api.ts` implemented (base URL, errors, types)
- [ ] **All sidebar items** — All show “Coming soon”; add CMS-focused features as needed
- [ ] **Dashboard** — Persistent mode (Conventional/AI), deeper navigation
- [ ] **Search UI** — No frontend calling SearchIQ (search, facets, voice, rerank)
- [ ] **CMS UI** — No UI for catalog CRUD, layout designer, storefront config
- [ ] **Auth in UI** — WebAuthn/session not wired end-to-end; protected routes
- [ ] **Smart search** — Align with publishing schema; deprecate legacy catalog_models
- [ ] **Dynamic pricing / Order** — Frontend not wired (APIs exist)
- [ ] **Setup wizard** — All steps persisted and used downstream
- [ ] **Tests** — Unit + integration + at least one E2E
- [ ] **Config** — `.env` and secrets; no hardcoded keys/DB in code
- [ ] **Docker** — Postgres DB name and credentials aligned with apps
- [ ] **Migrations** — Alembic (or equivalent) for schema changes
- [ ] **Docs** — Root README, OpenAPI, operator guide

## Appendix B — Phase Summary (One-Liner per Phase)

| Phase | Focus |
|-------|--------|
| **1** | Env, Docker, API client, migrations, health checks, minimal tests |
| **2** | CMS catalog + layout UI, auth in UI, roles, multi-tenant scope |
| **3** | Search UI, voice, suggestions, rerank; backend aligned to publishing |
| **4** | Ask Gene: LLM, context, tool use, safety |
| **5** | Dynamic pricing/order UI, more CMS features, observability |
| **6** | Redis cache, rate limits, security review, docs, performance |

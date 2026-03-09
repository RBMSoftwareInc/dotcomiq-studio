# Strategic Roadmap: World-Class CMS, AI-First, and Preview System

This document addresses three strategic questions for dotComIQ Studio:

1. **World-class extension** beyond base ATG BCC  
2. **AI-friendly capabilities**: RAG, agentic AI, minimal-merch AI  
3. **Preview system integration** (CMS + data systems + production look)  

*(Question 4 was left blank; you can add it and we can extend this doc.)*

---

## 1. World-Class Extension Beyond ATG BCC

Your base already mirrors ATG BCC (projects, locks, publish/unpublish, catalog hierarchy, layout/storefront). To make it **world-class** and go beyond:

### 1.1 Governance & Workflow (Beyond “Draft → Publish”)

| Capability | ATG BCC–style | World-class addition |
|------------|----------------|----------------------|
| **Status workflow** | Draft / Published | Add: `in_review`, `approved`, `scheduled`, `archived` with transitions and guards |
| **Approval** | Optional approver | **Multi-step approval** (e.g. Content Author → Editor → Approver → Publish); audit trail per step |
| **Scheduled publish/unpublish** | Often manual | **`publish_at` / `unpublish_at`** + scheduler (Celery/APScheduler) that promotes/rolls back by time |
| **Rollback** | Revert to previous live | **Version history UI** + “Revert to this version” for catalog/category/product (you already have `live_version` / `parent_version_id`) |
| **Publish history** | Log who published when | **Publish audit log** (who, what, when, from which project); queryable and visible in UI |

**Implementation direction**: Add `CMSWorkflowState` (entity_type, entity_id, state, entered_at, entered_by) and a small state machine; enforce in project/catalog routes. Use existing `CMSPermission` and roles (Publisher, Approver) for transitions.

### 1.2 RBAC & ACL (Enforcement + Fine-Grained)

| Area | Current | World-class |
|------|---------|-------------|
| **Permission enforcement** | Not applied in APIs | **Every** CMS/project API resolves user → role → permission for the action (view/create/edit/delete/lock/publish/approve/admin) |
| **Role matrix** | Single role string | **Role table** + role–permission matrix; optional **user ↔ roles** many-to-many |
| **Asset ACL** | None | Optional **per-asset or per-folder ACL** (principal, permission, allow/deny) evaluated after role |
| **Lock enforcement** | Locks exist, not enforced | **Edit/delete only if** user holds lock (or is admin); “Add to project” can auto-create project asset and optional lock |

This aligns with ATG BCC and with modern enterprise CMS (Contentful, Sanity, Adobe AEM) expectations.

### 1.3 Multi-Environment & Content Promotion

| Capability | Gap | World-class |
|------------|-----|-------------|
| **Environments** | Single DB | **Dev / Stage / Prod** (separate DBs or `environment` column); config-driven per deploy |
| **Content promotion** | None | **Export project/catalog bundle** (JSON/NDJSON) → **Import** in next environment; optional “Promote” button (export from dev → import to stage) |
| **Deployment** | Docker Compose only | **CI/CD** (build, test, deploy); **health/ready** endpoints; **Alembic** migrations; **runbook** for operators |

### 1.4 Content & Catalog Completeness

- **Content types**: Extend beyond catalog/product/SKU — **custom content types** (e.g. “Campaign”, “Banner”) with JSONB or EAV so merchants can define new entities without code.
- **Localization**: **Locale/currency** on catalog and store; draft/publish per locale.
- **Rich media**: **Asset pipeline** (upload → transform/crop → CDN URLs); **focal point** and **responsive image** variants for layout/preview.
- **Layout**: **Visual layout builder** (drag-drop fragments/widgets) with **preview** (see §3) and **versioning** of layout per store.

### 1.5 Observability & Reliability

- **Structured logging** (JSON), **metrics** (request count, latency per route), **tracing** (e.g. OpenTelemetry).
- **Rate limiting** on public and AI endpoints; **request validation** (e.g. Pydantic) on all APIs.
- **Caching**: Redis for hot paths (catalog by id, layout by store, storefront config).

---

## 2. AI-Friendly: RAG, Agentic AI, Minimal-Merch AI

Goal: **RAG**, **agentic AI**, and **minimal to almost no manual merchandising** (AI-driven discovery, placement, and content).

### 2.1 RAG (Retrieval-Augmented Generation)

**Purpose**: Ground LLM answers in your **catalog**, **content**, and **docs** so “Ask Gene” and other AI features give accurate, up-to-date answers.

| Component | What to add | Where |
|-----------|-------------|--------|
| **Document store** | Catalog + category + product + SKU text, storefront config summaries, CMS content, operator docs | Already have Postgres + FAISS; extend to **CMS content** and **layout/fragment** metadata |
| **Chunking** | Chunk long content (descriptions, docs) by token/semantic boundaries | New: `rag/chunking.py` (e.g. sentence-transformers–friendly chunk size) |
| **Embeddings** | Reuse sentence-transformers + FAISS; add **CMS content** and **project/catalog metadata** to the same index | Extend `searchengine/app/ai_vector/indexer.py` to ingest `publishing.cms_content`, layout names, store names |
| **Retrieval API** | `GET /api/v1/rag/retrieve?q=...&store_id=...&top_k=5` returning chunks + source (catalog_id, product_id, content_id) | New blueprint in backend or searchengine |
| **Ask Gene** | Replace mock with: **retrieve** (RAG) → **build prompt** (system + retrieved chunks + user question) → **LLM** (OpenAI/Claude/open-source) → **response** | `frontend` Ask Gene → backend `/api/v1/ask-gene` → RAG + LLM |

**Tech stack**: Keep FAISS + sentence-transformers; optionally add **LlamaIndex** or **LangChain** for chunking, retrieval, and prompt assembly if you want a framework. Otherwise minimal: your indexer + a “retrieve + prompt + LLM” service.

### 2.2 Agentic AI (Gene as an Agent)

**Purpose**: Gene doesn’t just answer — it **acts** (search catalog, open product, suggest layout change, run a report).

| Capability | Description | Implementation |
|------------|-------------|----------------|
| **Tools** | Gene can call: **search** (SearchIQ), **catalog lookup** (product/category by id), **project list**, **content by id** | Backend exposes **tool endpoints** or **OpenAI-compatible tool** definitions; LLM returns tool_calls → backend executes → return result to LLM → final answer |
| **Context** | Current page, selected catalog/product, project, user role (anonymized) | Inject into system prompt or as “user context” so Gene can say “For the product you have open…” |
| **Safety** | No PII in prompts; read-only by default; **write** (e.g. “add to project”) only with explicit user confirmation | Prompt rules + allowlist of tools; for destructive actions, return “I can do X if you confirm” and a confirmation UI |
| **Orchestration** | Multi-step: e.g. “Find products in category X, then show me the layout for store Y” | Use an **agent loop**: plan → tool 1 → tool 2 → … → answer (LangChain/LlamaIndex agents or a small custom loop) |

**Tech stack**: LLM with **function/tool calling** (OpenAI, Claude, or open-source with tool support); backend **tool executors**; optional **LangChain/LlamaIndex** for agent loop.

### 2.3 Minimal-Merch (AI-Driven Merchandising)

**Purpose**: Reduce manual work: **auto-rank**, **auto-categorize**, **auto-place**, **auto-content**.

| Feature | What it does | How to adopt |
|---------|----------------|--------------|
| **Search rerank** | You have reranker training; use it in production so **default sort** is “best match” without manual boost rules | Already in SearchIQ; expose “rerank” as default or toggle in storefront config |
| **Auto-categorization** | New product → AI suggests category (and optionally attributes) from name/description | Model: classifier or LLM with catalog categories as labels; API: `POST /api/v1/cms/products/suggest-category`; UI: “Suggest” in product form |
| **Auto-placement** | “Place this product on homepage” → AI suggests fragment/slot based on layout and product | Rule-based (e.g. “hero” slot = high-margin) or LLM: “Given layout L and product P, suggest widget/slot” |
| **Auto-content** | **Title/description generation** from bullet points or image; **subject lines** for campaigns | LLM + prompt templates; store in `CMSContent` or product description; optional **CMSAIPrompt** table for templates |
| **Personalization** | “For this user segment, show these products first” | Use SearchIQ + user segment (from profile or session); **personalized ranking** or **collection** per segment |
| **Smart collections** | “Products that match query X” or “Products similar to Y” as a **dynamic collection** | SearchIQ query + saved as “collection” (query + params); layout references collection id; no manual product list |

**Tech stack**:  
- **Rerank**: Existing SearchIQ.  
- **Auto-categorize**: Small classifier (e.g. sklearn/LightGBM) or LLM with categories in prompt.  
- **Auto-content**: LLM (same as Ask Gene) + templates.  
- **Personalization**: Segment store in Postgres/Redis; SearchIQ filter/boost by segment.

### 2.4 Other AI Tech Stacks / Concepts to Adopt

| Concept | Use in dotComIQ |
|---------|------------------|
| **Vector search everywhere** | Already FAISS for search; extend to “similar products”, “similar content”, “recommendations” via same index |
| **Structured output** | LLM returns JSON (e.g. category id, confidence) for auto-categorize and tool results; use **response_format** or post-processing |
| **Guardrails** | **NeMo Guardrails** or **Llama Guard**–style: filter unsafe output; PII redaction before sending to LLM |
| **Evaluation** | **RAG evals**: relevance of retrieved chunks; **answer evals**: factual vs hallucination; run offline or in CI |
| **Caching** | Cache frequent RAG retrievals and frequent “Ask Gene” answers (e.g. same question + same catalog snapshot → same answer) |
| **Multi-modal** | **Image → product** (upload image → find similar SKUs); **voice** already (Whisper); optional **image description** for accessibility and SEO |

---

## 3. Preview System Integration (The Big Gap)

**Problem**: CMS talks to many data systems (catalog, layout, storefront config, feeds, import/export). Delivering **one solid preview** that uses **modified assets** and matches the **current production site look** is hard.

### 3.1 Why Preview Is Hard

- **Data sources**: Catalog (working vs live), layout (fragments, widgets), storefront config (theme, cart, SEO), external feeds.
- **Assets**: Images, styles, scripts; preview must use **draft/working** assets when editing, not always live.
- **Fidelity**: Preview should look like the **real storefront** (same components, same theme, same breakpoints).
- **Isolation**: Preview must not affect production; often need **preview token** or **preview base URL**.

### 3.2 Proposed Architecture: Preview Service + Preview Storefront

| Layer | Role |
|-------|------|
| **Preview API** | Single backend endpoint that **aggregates** everything needed for one “preview context”: working catalog slice, layout, storefront config, theme, asset URLs (draft or live). |
| **Preview token** | Short-lived token (e.g. JWT) encoding: store_id, project_id, layout_id, **version** (working/live), optional user. Frontend and preview storefront use this to call Preview API. |
| **Preview storefront** | A **dedicated app** (or a mode of the same storefront) that: (1) reads **only** from Preview API (no live catalog DB); (2) renders the same components as production (same React/Vue components, same CSS variables from theme); (3) can switch “Preview working” vs “Preview live” via token or query param. |
| **Asset resolution** | Backend or CDN **preview asset URLs**: e.g. ` /api/v1/preview/asset/{asset_id}?version=working`. For working version, serve draft image/stylesheet; for live, serve production URL. |

### 3.3 Concrete Implementation Steps

1. **Preview context endpoint**  
   - `GET /api/v1/preview/context?store_id=...&project_id=...&version=working|live`  
   - Returns: storefront_config (theme, layout_config, …), layout (fragments, widgets), **catalog subset** (e.g. products in current project or first N products), **asset base URL** (preview vs production).  
   - All catalog/layout data **resolved for the requested version** (working = draft/head, live = published).

2. **Preview token**  
   - `POST /api/v1/preview/token` (auth required) with store_id, project_id, version.  
   - Returns JWT with short TTL (e.g. 15 min) and same params.  
   - Preview storefront sends token in header or query; Preview API validates token and returns context.

3. **Preview storefront app**  
   - **Option A**: Separate Next/Svelte app (e.g. `storefront-preview/`) that only calls Preview API and renders a **single layout** (same components as prod).  
   - **Option B**: Same storefront app with `?preview=1&token=...`; when preview=1, it uses Preview API and preview asset base URL instead of live APIs.  
   - Reuse **StorefrontConfig** (theme) to set CSS variables so preview looks like prod.

4. **Asset handling**  
   - **Working assets**: Stored in backend (e.g. `static/uploads/`) or object store; Preview API returns URLs like `/api/v1/preview/asset/{id}`.  
   - **Live assets**: Return production CDN URLs.  
   - Layout and catalog reference “asset id”; preview context resolves id → URL by version.

5. **Import/export and preview**  
   - **Export**: Already project/catalog bundle. For “preview after import”, run **import in a preview sandbox** (e.g. temp schema or temp DB), then point preview context at that sandbox so preview shows “what will go live after import”.  
   - **Preview of imported data**: Optional “Preview import” flow: upload bundle → backend creates temp project + applies bundle to temp schema → preview token for that temp project → user sees preview before committing import.

### 3.4 Summary: One Solid Preview

- **Single source of truth for preview**: Preview API that aggregates store + layout + catalog + assets for a given (store, project, version).  
- **Same look as production**: Preview storefront uses same theme (StorefrontConfig) and same component set; only data source is Preview API + preview asset URLs.  
- **Modified assets**: Use `version=working` and resolve asset IDs to draft uploads; `version=live` to production assets.  
- **Multiple data systems**: Catalog, layout, storefront config, and assets are all exposed through one **preview context** so the preview storefront stays simple and doesn’t talk to each system separately.

---

## 4. Question 4

You left question 4 blank. When you add it (e.g. performance, scalability, compliance, or another area), we can extend this document with a new section and concrete steps.

---

## Quick Reference: Priorities

| Priority | Area | Top 3 actions |
|----------|------|----------------|
| **World-class** | Governance | Workflow states + approval; permission enforcement; scheduled publish |
| **World-class** | RBAC | Enforce role/permission in all CMS/project APIs; lock check on edit |
| **AI** | RAG | Extend FAISS to CMS content; RAG retrieve API; Ask Gene → RAG + LLM |
| **AI** | Agentic | Give Gene tools (search, catalog lookup); agent loop with tool_calls |
| **AI** | Minimal-merch | Rerank default; auto-categorize; auto-content (titles/descriptions) |
| **Preview** | Core | Preview context API; preview token; preview storefront (or preview mode) |
| **Preview** | Assets | Preview asset URLs (working vs live); same theme/components as prod |

This roadmap should give you a clear path to world-class CMS, AI-first features (RAG, agentic, minimal-merch), and a single, solid preview that matches production look and supports working vs live assets and multi-source data.

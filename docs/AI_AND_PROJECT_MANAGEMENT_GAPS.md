# What Else Is Missing? AI-Driven & Agentic Project Management

This doc answers, at a **conceptual level (no code)**:

1. What else is missing in the project overall?
2. Did we consider **AI-driven project management**?
3. **Agentic AI–driven project management**?
4. What **AI / RAG / agent** capabilities can we adopt here?

---

## 1. What Else Is Missing (Non-AI)

From the existing gaps docs, the following are still **not** done:

| Area | Still missing |
|------|----------------|
| **Auth** | Auth in UI (login, protected routes); session/WebAuthn wired end-to-end; identity passed to API so ENFORCE_CMS_AUTH can be used in production. |
| **Asset upload** | Image/asset upload API + attach to product/SKU; use in catalog UI. |
| **Publishing** | Scheduled publish/unpublish (date/time); rollback to previous live version; working vs live preview in UI; optional SKU-level publish. |
| **Project** | Project members / assignees (beyond `created_by`); project-level permissions (e.g. “can edit this project”); optional lock enforcement on catalog edit when asset is in a project. |
| **Deployment** | Dev/stage/prod environments; content promotion (export/import between envs); CI/CD pipeline; health/ready and migrations are done. |
| **RBAC/ACL** | Permission enforcement is implemented but gated by ENFORCE_CMS_AUTH; role matrix is defined; optional per-asset ACL not implemented. |
| **Observability** | Structured logging, metrics, tracing (e.g. OpenTelemetry). |
| **Tests** | Unit + integration + at least one E2E. |
| **Ask Gene (real)** | Still mock; no real LLM, no RAG, no tool use. |

So: **auth in UI**, **asset upload**, **scheduled publish/rollback**, **environments + promotion**, **CI/CD**, **observability**, **tests**, and **real Ask Gene** are the main remaining non-AI gaps.

---

## 2. Did We Consider AI-Driven Project Management?

**Short answer: not explicitly.**

- **“Project” in this codebase** = **CMS project** (content/catalog workspace): create project → add assets (catalog/category/product/sku) → lock/unlock → submit for approval → approve → publish. It is **not** PMI-style project management (Gantt, tasks, timelines).
- **Current docs** (PROJECT_UNDERSTANDING, STRATEGIC_ROADMAP, gaps docs) focus on:
  - CMS project **lifecycle** (workflow, lock, approve, publish, audit).
  - **Ask Gene** as a general assistant (search, catalog, layout) with RAG and tools.
- There is **no** dedicated section on **AI-driven CMS project management** — i.e. AI that **helps run and improve** that lifecycle (suggest assets, suggest when to submit, summarize status, predict readiness, suggest assignees, etc.).

So: **AI-driven project management** (for CMS projects) was **not** explicitly considered; it’s a **gap and an opportunity**.

---

## 3. Agentic AI–Driven Project Management?

**Short answer: the roadmap is “Gene as agent” in general, not “agent for CMS project management” specifically.**

- **STRATEGIC_ROADMAP** describes **agentic AI** as:
  - Gene **acts** via **tools**: search, catalog lookup, project list, content by id.
  - Context: current page, selected product, project, user role.
  - Multi-step orchestration (e.g. “Find products in category X, then show layout for store Y”).
- So the **agent** is **Ask Gene** acting on **search/catalog/layout/content**, not an agent whose **primary job** is to **manage CMS projects** (suggest next steps, nudge submit/approve, summarize projects, recommend assets, etc.).

**What “agentic AI–driven project management” could mean here:**

- A **project-focused agent** (could still be Gene with extra tools) that can:
  - **List / inspect projects** (e.g. “Which projects are in_review?”).
  - **Summarize a project** (assets, locks, status, last activity).
  - **Suggest assets to add** (e.g. “Products similar to what’s already in this project” or “Categories that match this project’s theme”).
  - **Suggest next steps** (e.g. “Project X has no locks; ready to submit for approval?”).
  - **Predict “ready to publish”** (e.g. all assets reviewed, no open locks, approval done).
  - **Act with user confirmation**: “Submit project X for approval?” → user confirms → agent calls submit API.

So: **agentic AI for project management** = **same agent stack** (LLM + tools + context), but **add project-lifecycle tools and project-aware context**, and optionally a **dedicated “project assistant” mode** or UX.

---

## 4. AI / RAG / Agent Concepts We Can Adopt

Below is a concise list of **AI concepts** that fit this codebase (from STRATEGIC_ROADMAP and extensions).

### 4.1 Already in the roadmap (STRATEGIC_ROADMAP)

| Concept | Purpose | Where it fits |
|--------|---------|----------------|
| **RAG** | Ground answers in catalog, content, docs | Ask Gene: retrieve (FAISS + CMS content) → prompt → LLM → answer; reduce hallucination. |
| **Agentic AI (Gene)** | Gene **does** things, not only answers | Tools: search, catalog lookup, project list, content by id; agent loop for multi-step tasks. |
| **Vector search** | Similar products, similar content, recommendations | Extend FAISS to “similar to this product”, “content like this”, collections. |
| **Structured output** | LLM returns JSON (e.g. category id, confidence) | Auto-categorize, tool results, suggest-category API. |
| **Guardrails** | Safe output; PII redaction | Before/after LLM; NeMo Guardrails / Llama Guard–style. |
| **RAG evals** | Relevance of retrieved chunks; factual answers | Offline or CI to improve RAG and prompts. |
| **Minimal-merch** | Less manual merchandising | Auto-categorize, auto-placement, auto-content (titles, descriptions), smart collections. |

### 4.2 Add for **AI-driven project management**

| Concept | What it adds |
|--------|----------------|
| **Project-aware RAG** | Index project metadata, asset names, log messages; Gene (or project agent) can answer “What’s in project X?” from retrieved context. |
| **Project-lifecycle tools** | Tools: `list_projects`, `get_project`, `get_project_assets`, `get_project_locks`, `submit_for_approval`, `approve_project` (with user confirmation). Gene or a project agent uses these to act on projects. |
| **Project summarization** | LLM + context (assets, status, logs) → short summary (“Project ‘Summer Catalog’ has 12 assets, 2 locked, ready for approval”). |
| **Suggest assets for project** | “Add products similar to what’s in this project” or “Categories that match this project name/description”: use vector similarity (FAISS) or LLM over catalog metadata. |
| **Next-step suggestions** | Rule-based or LLM: “Project X is draft, has 5 assets, no locks → suggest: Submit for approval.” Shown in UI or via Gene. |
| **Readiness / risk** | Simple logic or small model: “Ready to publish?” (e.g. approved, no blocking locks, required assets present). |

### 4.3 Other AI concepts that fit

| Concept | Use here |
|--------|----------|
| **Voice** | Already Whisper for search; extend to “voice command for Gene” or “voice in project UI” (e.g. “Submit this project for approval”). |
| **Multi-turn / memory** | Gene remembers last few turns or session so “Add that to project X” works without repeating. |
| **Personalization** | Per-user or per-role: Gene’s suggestions (e.g. “projects you care about”, “next actions”) depend on role (editor vs approver). |
| **Caching** | Cache RAG retrievals and frequent Gene answers (e.g. same question + same catalog snapshot → same answer) to save cost and latency. |
| **Evaluation** | Evals for RAG (retrieval quality) and for agent (tool choice accuracy, task success); run in CI or offline. |

---

## 5. Summary

| Question | Answer |
|----------|--------|
| **What else is missing?** | Auth in UI, asset upload, scheduled publish/rollback, environments+promotion, CI/CD, observability, tests, real Ask Gene (RAG + LLM + tools). |
| **AI-driven project management?** | **Not** explicitly considered yet. Opportunity: AI that suggests assets, next steps, summaries, readiness for **CMS projects**. |
| **Agentic AI–driven project management?** | Roadmap has **Gene as agent** (search, catalog, layout). **Project-specific agent** = same stack + **project-lifecycle tools** and **project-aware context** (and optional dedicated project assistant UX). |
| **AI/RAG concepts to adopt?** | **RAG** (Ask Gene + CMS content), **agentic Gene** (tools + loop), **vector search** (similar products/content), **structured output**, **guardrails**, **evals**, **minimal-merch** (auto-categorize, auto-content). **Add**: **project-aware RAG**, **project tools**, **project summarization**, **suggest assets / next steps / readiness** for AI-driven project management. |

No code in this doc; it’s a capability and gap overview. Implementation would go in roadmap phases (e.g. Phase 4 Ask Gene + project tools, then project-specific RAG and UX).

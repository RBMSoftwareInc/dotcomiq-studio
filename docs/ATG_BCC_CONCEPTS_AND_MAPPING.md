# ATG BCC Concepts — Project, Publishing, ACL & Role-Based Control

This document summarizes how **ATG BCC** (Oracle Commerce / Web Commerce Business Control Center) handles **projects**, **publishing**, **asset ACL**, and **role-based control**, and how these map to dotComIQ Studio.

---

## 1. ATG BCC Core Concepts

### 1.1 Projects (Workspaces)

- **Project** = a workspace where content/assets are edited before going live.
- Multiple users can be assigned to a project; work is done in the project context.
- **Project asset** = a reference to a content item (or catalog entity) that is “in” the project. The project holds the working version; the repository holds the live version.
- **Locking**: In a project, a user can **lock** an asset for editing (check-out). Only the locker (or an admin) can edit until the lock is released (check-in). This avoids conflicting edits.
- **Project lifecycle**: Create project → add assets to project → edit (with locks) → submit for approval / publish → content goes live.

### 1.2 Publishing (Promotion to Live)

- **Publishing** = promoting content from a **working** state (in project/draft) to a **live** (published) state.
- **Versioning**: Assets typically have:
  - **Working version** = current edits in the project.
  - **Live version** = what is visible on the storefront.
- **Publish action**: Copies or promotes the working version to live (sets live version, status = published). Often there is an **approval** step (e.g. approver role) before publish.
- **Unpublish / recall**: Revert or take content off live (back to draft or archive).

### 1.3 Asset ACL (Access Control List)

- **ACL** = per-asset (or per-folder/type) rules that define **who can do what**.
- **Principal** = user or role (e.g. `user:123`, `role:editor`).
- **Permission** = action: e.g. **view**, **create**, **edit**, **delete**, **lock**, **publish**, **approve**, **admin**.
- **ACL entry** = (principal, permission, allow/deny). Example: `(role:editor, edit, allow)`.
- **Evaluation**: When a user acts on an asset, the system checks ACL (and often role): e.g. “Can this user edit this asset?” → check user’s roles and asset ACL.
- **Inheritance**: ACL can be defined at folder/project level and inherited by children; or default ACL by asset type.

### 1.4 Role-Based Control (RBAC)

- **Roles** = named sets of permissions (e.g. **Content Author**, **Editor**, **Publisher**, **Admin**).
- **User** has one or more roles (e.g. “John is Editor and Publisher”).
- **Typical roles and permissions**:

| Role           | View | Create | Edit | Delete | Lock | Publish | Approve | Admin |
|----------------|------|--------|------|--------|------|---------|---------|-------|
| Viewer         | ✓    |        |      |        |      |         |         |       |
| Content Author | ✓    | ✓      | own  | own    | own  |         |         |       |
| Editor         | ✓    | ✓      | ✓    | ✓      | ✓    |         |         |       |
| Publisher      | ✓    | ✓      | ✓    | ✓      | ✓    | ✓       |         |       |
| Approver       | ✓    | ✓      | ✓    | ✓      | ✓    |         | ✓       |       |
| Admin          | ✓    | ✓      | ✓    | ✓      | ✓    | ✓       | ✓       | ✓     |

- **Scope**: Permissions can be scoped by **project**, **folder**, **asset type**, or **asset**. So “Editor” might mean “edit only in Project X” or “edit all products”.

### 1.5 Flows (Simplified)

1. **Edit in project**  
   User opens project → sees assets in project → checks out (locks) asset → edits → saves → checks in (releases lock). Optional: submit for approval.

2. **Publish**  
   User with publish permission (or approver) runs “Publish” on a project or selected assets → working version becomes live version → status = published.

3. **Access check**  
   On every view/edit/delete/publish: resolve user → roles → permissions; optionally check asset ACL → allow or deny.

---

## 2. Mapping to dotComIQ Studio (Current vs. ATG-Like)

| ATG BCC Concept        | dotComIQ current model / API                         | Gap / direction |
|------------------------|------------------------------------------------------|------------------|
| **Project**            | `CMSProject`; project CRUD + project assets, logs   | ✓ Present        |
| **Project asset**      | `CMSProjectAsset` (content_id, version_id, lock)     | ✓ Present; could link catalog entities too |
| **Working vs live**    | Catalog: `status` (draft/published), `live_version` | ✓ Present        |
| **Publish / Unpublish**| APIs: publish/unpublish catalog, category, product  | ✓ Present        |
| **Lock**               | `CMSLock`; `CMSProjectAsset.is_locked`, `locked_by`; catalog `locked_by` | Lock APIs and UI not wired |
| **User**               | `CMSUser` (role on user)                            | ✓ Present        |
| **Role**               | `CMSUser.role` (single string)                       | Could add role table + many-to-many |
| **Permission**         | `CMSPermission` (user_id, scope_type, scope_id, permission) | Not used in APIs; no enforcement |
| **ACL per asset**      | —                                                    | No ACL table or checks |

---

## 3. What Exists in dotComIQ Today

- **Projects**: Create, update, delete; list assets and logs; add log. No “add catalog item to project” or “lock this catalog item in project” yet.
- **Publishing**: Catalog/category/product have draft/published; publish and unpublish APIs and UI.
- **Users**: `CMSUser` with `role` (single string).
- **Permissions**: `CMSPermission` table (user_id, scope_type, scope_id, permission) — **not enforced** in CMS or project APIs.
- **Locks**: `CMSLock` and `CMSProjectAsset.is_locked` / `locked_by` exist in schema but no lock/unlock API or UI.

---

## 4. Suggested Additions (ATG-Aligned)

To align with ATG BCC–style project, publishing, and ACL/RBAC:

### 4.1 Role-based access (RBAC)

- **Option A**: Keep single `CMSUser.role`; define a **permission matrix** (e.g. role “editor” → view, create, edit, delete on scope “catalog”).
- **Option B**: Add `CMSRole` table and `user_roles` (user_id, role_id); add `CMSRolePermission` (role_id, permission, scope_type). Then enforce in APIs: “user can edit catalog only if has role with permission edit:catalog”.

**Enforcement**: Before each CMS/project API (create/update/delete/publish), resolve current user (from session/token), then check permission for the action and scope (e.g. catalog, project, asset).

### 4.2 Asset ACL (optional, per-asset)

- Add **ACL table** (e.g. `cms_asset_acl`): `entity_type` (catalog/category/product/sku), `entity_id`, `principal_type` (user/role), `principal_id`, `permission` (view/edit/delete/publish), `allow` (boolean).
- On each request: after role check, optionally check ACL for that (entity_type, entity_id) and principal; deny if no allow.

### 4.3 Lock flow (project + catalog)

- **Lock API**: `POST /api/v1/cms/lock` with `entity_type`, `entity_id`, `project_id` → create `CMSLock` (or set catalog row `locked_by`); return lock token.
- **Unlock API**: `POST /api/v1/cms/unlock` with lock id or (entity_type, entity_id) and user/project.
- **Catalog/project APIs**: Before edit/delete, require “user holds lock” or “user is admin”. Optionally: “add to project” = create `CMSProjectAsset` and optionally lock.

### 4.4 Project ↔ catalog linkage

- Allow “adding a catalog (or category/product) to a project”: e.g. `CMSProjectAsset` with `entity_type` + `entity_id` pointing at catalog entity, not only `content_id`.
- List “assets in project” as catalog items; lock state shown in UI; edit in project respects lock and permissions.

---

## 5. Summary

- **ATG BCC** uses **projects** as workspaces, **publishing** to promote working → live, **ACL** for per-asset (or scope) allow/deny, and **roles** for view/create/edit/delete/lock/publish/approve/admin.
- dotComIQ already has **projects**, **publish/unpublish** for catalog, **users with role**, and **permission/lock** tables but **no enforcement** and no lock/publish RBAC or ACL checks.
- To mirror ATG BCC: add **permission checks** (from role and optionally ACL), **lock/unlock** APIs and UI, and optionally **project–catalog linkage** and **ACL table** for fine-grained, asset-level control (view/edit/create/delete/publish).

If you want, next step can be: (1) define a small role/permission matrix and enforce it in CMS and project APIs, and (2) add lock/unlock endpoints and wire them (and lock state) into the catalog and project UIs.

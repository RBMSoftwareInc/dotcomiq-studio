<script>
  import { onMount } from 'svelte';
  import CmsStudioLayout from '$lib/cms/CmsStudioLayout.svelte';
  import { projectApi, authApi } from '$lib/cms/cmsApi.js';

  const ENTITY_TYPES = ['catalog', 'category', 'product', 'sku'];

  let projects = [];
  let selectedId = null;
  let project = null;
  let assets = [];
  let locks = [];
  let members = [];
  let logs = [];
  let users = [];
  let loading = true;
  let error = '';
  let tab = 0; // 0 Assets, 1 Locks, 2 Members, 3 Logs

  let newName = '';
  let newDescription = '';
  let importFileInput = null;

  let addAssetOpen = false;
  let addAssetEntityType = 'catalog';
  let addAssetEntityId = '';

  let addMemberOpen = false;
  let addMemberUserId = '';
  let addMemberRole = 'viewer';

  let addLogOpen = false;
  let newLogAction = '';
  let newLogMessage = '';

  onMount(() => {
    loadProjects();
    authApi.users().then((d) => (users = Array.isArray(d) ? d : [])).catch(() => (users = []));
  });

  async function loadProjects() {
    loading = true;
    error = '';
    try {
      projects = await projectApi.list();
      projects = Array.isArray(projects) ? projects : [];
    } catch (e) {
      error = e.message || e.body || 'Failed to load projects';
      projects = [];
    } finally {
      loading = false;
    }
  }

  async function loadProjectDetail(id) {
    if (id == null) {
      project = null;
      assets = [];
      locks = [];
      members = [];
      logs = [];
      return;
    }
    loading = true;
    error = '';
    try {
      project = await projectApi.get(id);
      assets = await projectApi.getAssets(id);
      assets = Array.isArray(assets) ? assets : [];
      locks = await projectApi.getLocks(id);
      locks = Array.isArray(locks) ? locks : [];
      members = await projectApi.getMembers(id);
      members = Array.isArray(members) ? members : [];
      logs = await projectApi.getLogs(id);
      logs = Array.isArray(logs) ? logs : [];
    } catch (e) {
      error = e.message || e.body || 'Failed to load project';
      project = null;
      assets = [];
      locks = [];
      members = [];
      logs = [];
    } finally {
      loading = false;
    }
  }

  function selectProject(p) {
    selectedId = p.id;
    loadProjectDetail(p.id);
  }

  async function handleCreate() {
    if (!newName.trim()) return;
    error = '';
    try {
      const res = await projectApi.create({ name: newName.trim(), description: newDescription.trim() || undefined });
      await loadProjects();
      selectedId = res.project_id;
      await loadProjectDetail(res.project_id);
      newName = '';
      newDescription = '';
    } catch (e) {
      error = e.message || e.body || 'Create failed';
    }
  }

  async function handleExport() {
    if (selectedId == null || !project) return;
    error = '';
    try {
      const payload = await projectApi.exportProject(selectedId);
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `project-${(project.name || selectedId).replace(/\s+/g, '-')}-export.json`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      error = e.message || e.body || 'Export failed';
    }
  }

  function handleImportClick() {
    importFileInput?.click();
  }

  async function handleImportChange(ev) {
    const file = ev.target.files?.[0];
    if (!file) return;
    error = '';
    try {
      const text = await file.text();
      const payload = JSON.parse(text);
      if (!payload?.project?.name) {
        error = 'Invalid export file: project.name required';
        return;
      }
      const res = await projectApi.importProject(payload);
      await loadProjects();
      selectedId = res.project_id;
      await loadProjectDetail(res.project_id);
    } catch (e) {
      error = e.message || e.body || 'Import failed';
    }
    ev.target.value = '';
  }

  async function handleDelete(id, name) {
    if (!confirm(`Delete project "${name}"?`)) return;
    error = '';
    try {
      await projectApi.delete(id);
      if (selectedId === id) {
        selectedId = null;
        project = null;
        assets = [];
        locks = [];
        members = [];
        logs = [];
      }
      await loadProjects();
    } catch (e) {
      error = e.message || e.body || 'Delete failed';
    }
  }

  async function handlePublish() {
    if (selectedId == null || !confirm('Publish all catalog assets in this project?')) return;
    error = '';
    try {
      await projectApi.publishProject(selectedId);
      await loadProjectDetail(selectedId);
    } catch (e) {
      error = e.message || e.body || 'Publish failed';
    }
  }

  async function handleSubmitForApproval() {
    if (selectedId == null) return;
    error = '';
    try {
      await projectApi.submitForApproval(selectedId);
      await loadProjectDetail(selectedId);
    } catch (e) {
      error = e.message || e.body || 'Submit failed';
    }
  }

  async function handleApprove() {
    if (selectedId == null || !confirm('Approve this project for publishing?')) return;
    error = '';
    try {
      await projectApi.approve(selectedId);
      await loadProjectDetail(selectedId);
    } catch (e) {
      error = e.message || e.body || 'Approve failed';
    }
  }

  async function handleAddAsset() {
    const eid = addAssetEntityId.trim() ? parseInt(addAssetEntityId.trim(), 10) : NaN;
    if (selectedId == null || !eid || !Number.isFinite(eid)) return;
    error = '';
    try {
      await projectApi.addAsset(selectedId, { entity_type: addAssetEntityType, entity_id: eid });
      addAssetOpen = false;
      addAssetEntityId = '';
      await loadProjectDetail(selectedId);
    } catch (e) {
      error = e.message || e.body || 'Add asset failed';
    }
  }

  async function handleRemoveAsset(assetId) {
    if (selectedId == null || !confirm('Remove this asset from the project?')) return;
    error = '';
    try {
      await projectApi.removeAsset(selectedId, assetId);
      await loadProjectDetail(selectedId);
    } catch (e) {
      error = e.message || e.body || 'Remove failed';
    }
  }

  async function handleLock(entityType, entityId) {
    if (selectedId == null) return;
    error = '';
    try {
      await projectApi.lock({ project_id: selectedId, entity_type: entityType, entity_id: entityId });
      await loadProjectDetail(selectedId);
    } catch (e) {
      error = e.message || e.body || 'Lock failed';
    }
  }

  async function handleUnlock(asset) {
    if (selectedId == null) return;
    error = '';
    try {
      await projectApi.unlock({ project_id: selectedId, entity_type: asset.entity_type, entity_id: asset.entity_id });
      await loadProjectDetail(selectedId);
    } catch (e) {
      error = e.message || e.body || 'Unlock failed';
    }
  }

  async function handleAddMember() {
    const uid = addMemberUserId ? parseInt(addMemberUserId, 10) : NaN;
    if (selectedId == null || !uid || !Number.isFinite(uid)) return;
    error = '';
    try {
      await projectApi.addMember(selectedId, { user_id: uid, role: addMemberRole });
      addMemberOpen = false;
      addMemberUserId = '';
      addMemberRole = 'viewer';
      await loadProjectDetail(selectedId);
    } catch (e) {
      error = e.message || e.body || 'Add member failed';
    }
  }

  async function handleRemoveMember(memberId) {
    if (selectedId == null || !confirm('Remove this member from the project?')) return;
    error = '';
    try {
      await projectApi.removeMember(selectedId, memberId);
      await loadProjectDetail(selectedId);
    } catch (e) {
      error = e.message || e.body || 'Remove failed';
    }
  }

  async function handleAddLog() {
    if (selectedId == null || !newLogAction.trim()) return;
    error = '';
    try {
      await projectApi.addLog(selectedId, { action: newLogAction.trim(), message: newLogMessage || undefined });
      newLogAction = '';
      newLogMessage = '';
      addLogOpen = false;
      await loadProjectDetail(selectedId);
    } catch (e) {
      error = e.message || e.body || 'Add log failed';
    }
  }
</script>

<CmsStudioLayout>
  <div class="mt-4">
    <h1 class="mb-1 text-2xl font-semibold text-gray-800">Projects</h1>
    <p class="mb-4 text-sm text-gray-600">Manage projects, assets, locks, members, and publish workflow.</p>

    {#if error}
      <p class="mb-4 rounded border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>
    {/if}

    <div class="mb-4 flex flex-wrap items-center gap-2">
      <input type="text" bind:value={newName} placeholder="New project name" class="rounded border border-gray-300 px-3 py-1.5 text-sm" />
      <input type="text" bind:value={newDescription} placeholder="Description (optional)" class="rounded border border-gray-300 px-3 py-1.5 text-sm" />
      <button type="button" class="rounded bg-blue-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50" disabled={!newName.trim()} on:click={handleCreate}>Create</button>
      <button type="button" class="rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100" on:click={handleImportClick}>Import project</button>
      <input type="file" accept=".json,application/json" class="hidden" bind:this={importFileInput} on:change={handleImportChange} />
      {#if selectedId != null && project}
        <button type="button" class="rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100" on:click={handleExport}>Export</button>
        {#if project.status === 'draft'}
          <button type="button" class="rounded border border-amber-500 px-3 py-1.5 text-sm text-amber-700 hover:bg-amber-50" on:click={handleSubmitForApproval}>Submit for approval</button>
        {/if}
        {#if project.status === 'in_review'}
          <button type="button" class="rounded bg-amber-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-amber-700" on:click={handleApprove}>Approve</button>
        {/if}
        <button type="button" class="rounded bg-green-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-green-700" on:click={handlePublish}>Publish project</button>
        <button type="button" class="rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100" on:click={() => { selectedId = null; project = null; assets = []; locks = []; members = []; logs = []; }}>← Back to list</button>
      {/if}
    </div>

    {#if loading && projects.length === 0}
      <p class="text-gray-500">Loading projects…</p>
    {:else if selectedId == null}
      <div class="rounded border border-gray-300 bg-white">
        {#if projects.length === 0}
          <p class="p-4 text-gray-500">No projects. Create one or import an export file.</p>
        {:else}
          <ul class="divide-y divide-gray-200">
            {#each projects as p}
              <li class="flex items-center justify-between px-4 py-3 hover:bg-gray-50">
                <button type="button" class="flex-1 text-left font-medium text-gray-800" on:click={() => selectProject(p)}>{p.name}</button>
                <span class="rounded px-2 py-0.5 text-xs {p.status === 'published' ? 'bg-green-100 text-green-800' : p.status === 'in_review' ? 'bg-amber-100 text-amber-800' : 'bg-gray-100 text-gray-700'}">{p.status || 'draft'}</span>
                <button type="button" class="ml-2 text-red-600 hover:text-red-800" on:click|stopPropagation={() => handleDelete(p.id, p.name)}>Delete</button>
              </li>
            {/each}
          </ul>
        {/if}
      </div>
    {:else if project}
      <div class="rounded border border-gray-300 bg-gray-50 p-4">
        <h2 class="text-lg font-semibold text-gray-800">{project.name}</h2>
        <p class="text-sm text-gray-600">{project.description || '—'}</p>
        <p class="mt-1 text-xs text-gray-500">Status: <span class="rounded px-1.5 py-0.5 {project.status === 'published' ? 'bg-green-100' : project.status === 'in_review' ? 'bg-amber-100' : 'bg-gray-200'}">{project.status || 'draft'}</span></p>

        <div class="mt-4 flex gap-1 border-b border-gray-300">
          <button type="button" class="rounded-t px-3 py-2 text-sm font-medium {tab === 0 ? 'bg-white border border-b-0 border-gray-300' : 'hover:bg-gray-200'}" on:click={() => (tab = 0)}>Assets</button>
          <button type="button" class="rounded-t px-3 py-2 text-sm font-medium {tab === 1 ? 'bg-white border border-b-0 border-gray-300' : 'hover:bg-gray-200'}" on:click={() => (tab = 1)}>Locks</button>
          <button type="button" class="rounded-t px-3 py-2 text-sm font-medium {tab === 2 ? 'bg-white border border-b-0 border-gray-300' : 'hover:bg-gray-200'}" on:click={() => (tab = 2)}>Members</button>
          <button type="button" class="rounded-t px-3 py-2 text-sm font-medium {tab === 3 ? 'bg-white border border-b-0 border-gray-300' : 'hover:bg-gray-200'}" on:click={() => (tab = 3)}>Logs</button>
        </div>

        {#if tab === 0}
          <div class="border-t border-gray-200 bg-white p-4">
            <div class="mb-3 flex items-center justify-between">
              <h3 class="font-medium text-gray-800">Assets ({assets.length})</h3>
              <button type="button" class="rounded bg-blue-600 px-2 py-1 text-xs font-medium text-white hover:bg-blue-700" on:click={() => { addAssetOpen = true; addAssetEntityId = ''; }}>Add asset</button>
            </div>
            {#if assets.length === 0}
              <p class="text-sm text-gray-500">No assets. Add catalog entities (entity_type + entity_id from Catalog Manager).</p>
            {:else}
              <ul class="space-y-1">
                {#each assets as a}
                  <li class="flex flex-wrap items-center justify-between gap-2 rounded border border-gray-200 bg-white px-3 py-2 text-sm">
                    <span class="font-medium">{a.display_name || `${a.entity_type} #${a.entity_id}`}</span>
                    <span class="rounded bg-gray-200 px-1.5 py-0.5 text-xs">{a.entity_type}</span>
                    {#if a.is_locked}<span class="text-amber-600 text-xs">Locked</span>{/if}
                    <div class="flex gap-1">
                      {#if a.is_locked}
                        <button type="button" class="rounded px-2 py-0.5 text-xs hover:bg-amber-100" on:click={() => handleUnlock(a)}>Unlock</button>
                      {:else}
                        <button type="button" class="rounded px-2 py-0.5 text-xs hover:bg-gray-200" on:click={() => handleLock(a.entity_type, a.entity_id)}>Lock</button>
                      {/if}
                      <button type="button" class="rounded px-2 py-0.5 text-xs text-red-600 hover:bg-red-50" on:click={() => handleRemoveAsset(a.id)}>Remove</button>
                    </div>
                  </li>
                {/each}
              </ul>
            {/if}
          </div>
        {:else if tab === 1}
          <div class="border-t border-gray-200 bg-white p-4">
            <h3 class="mb-2 font-medium text-gray-800">Active locks ({locks.length})</h3>
            {#if locks.length === 0}
              <p class="text-sm text-gray-500">No active locks.</p>
            {:else}
              <ul class="space-y-1 text-sm">
                {#each locks as l}
                  <li class="rounded border border-gray-200 px-3 py-2">{l.entity_type} #{l.entity_id} — {l.display_name || '—'} (locked)</li>
                {/each}
              </ul>
            {/if}
          </div>
        {:else if tab === 2}
          <div class="border-t border-gray-200 bg-white p-4">
            <div class="mb-3 flex items-center justify-between">
              <h3 class="font-medium text-gray-800">Members ({members.length})</h3>
              <button type="button" class="rounded bg-blue-600 px-2 py-1 text-xs font-medium text-white hover:bg-blue-700" on:click={() => { addMemberOpen = true; addMemberUserId = ''; addMemberRole = 'viewer'; }}>Add member</button>
            </div>
            {#if members.length === 0}
              <p class="text-sm text-gray-500">No members.</p>
            {:else}
              <ul class="space-y-1">
                {#each members as m}
                  <li class="flex items-center justify-between rounded border border-gray-200 px-3 py-2 text-sm">
                    <span>{m.user_name || m.user_email || `User #${m.user_id}`} — {m.role}</span>
                    <button type="button" class="rounded px-2 py-0.5 text-xs text-red-600 hover:bg-red-50" on:click={() => handleRemoveMember(m.id)}>Remove</button>
                  </li>
                {/each}
              </ul>
            {/if}
          </div>
        {:else}
          <div class="border-t border-gray-200 bg-white p-4">
            <div class="mb-3 flex items-center justify-between">
              <h3 class="font-medium text-gray-800">Logs</h3>
              <button type="button" class="rounded bg-blue-600 px-2 py-1 text-xs font-medium text-white hover:bg-blue-700" on:click={() => { addLogOpen = true; newLogAction = ''; newLogMessage = ''; }}>Add log</button>
            </div>
            {#if logs.length === 0}
              <p class="text-sm text-gray-500">No logs.</p>
            {:else}
              <ul class="space-y-1 text-sm">
                {#each logs as l}
                  <li class="rounded border border-gray-200 px-3 py-2">{l.action} {#if l.message}— {l.message}{/if} <span class="text-gray-500">{l.timestamp ? new Date(l.timestamp).toLocaleString() : ''}</span></li>
                {/each}
              </ul>
            {/if}
          </div>
        {/if}
      </div>
    {/if}
  </div>

  <!-- Add asset modal -->
  {#if addAssetOpen}
    <div class="fixed inset-0 z-50 flex items-center justify-center bg-black/40" role="button" tabindex="-1" on:click={() => (addAssetOpen = false)} on:keydown={(e) => e.key === 'Escape' && (addAssetOpen = false)}>
      <div class="w-full max-w-sm rounded-lg bg-white p-4 shadow-lg" on:click|stopPropagation on:keydown|stopPropagation>
        <h3 class="mb-3 text-lg font-semibold">Add asset</h3>
        <label class="mb-1 block text-sm font-medium text-gray-700">Entity type</label>
        <select class="mb-3 w-full rounded border border-gray-300 px-3 py-2 text-sm" bind:value={addAssetEntityType}>
          {#each ENTITY_TYPES as et}
            <option value={et}>{et}</option>
          {/each}
        </select>
        <label class="mb-1 block text-sm font-medium text-gray-700">Entity ID</label>
        <input type="number" bind:value={addAssetEntityId} class="mb-3 w-full rounded border border-gray-300 px-3 py-2 text-sm" placeholder="e.g. 1" />
        <div class="flex justify-end gap-2">
          <button type="button" class="rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100" on:click={() => (addAssetOpen = false)}>Cancel</button>
          <button type="button" class="rounded bg-blue-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50" disabled={!addAssetEntityId.trim()} on:click={handleAddAsset}>Add</button>
        </div>
      </div>
    </div>
  {/if}

  <!-- Add member modal -->
  {#if addMemberOpen}
    <div class="fixed inset-0 z-50 flex items-center justify-center bg-black/40" role="button" tabindex="-1" on:click={() => (addMemberOpen = false)} on:keydown={(e) => e.key === 'Escape' && (addMemberOpen = false)}>
      <div class="w-full max-w-sm rounded-lg bg-white p-4 shadow-lg" on:click|stopPropagation on:keydown|stopPropagation>
        <h3 class="mb-3 text-lg font-semibold">Add member</h3>
        <label class="mb-1 block text-sm font-medium text-gray-700">User</label>
        <select class="mb-3 w-full rounded border border-gray-300 px-3 py-2 text-sm" bind:value={addMemberUserId}>
          <option value="">Select…</option>
          {#each users as u}
            <option value={u.id}>{u.name || u.email} ({u.role})</option>
          {/each}
        </select>
        <label class="mb-1 block text-sm font-medium text-gray-700">Role</label>
        <select class="mb-3 w-full rounded border border-gray-300 px-3 py-2 text-sm" bind:value={addMemberRole}>
          <option value="viewer">viewer</option>
          <option value="editor">editor</option>
          <option value="admin">admin</option>
        </select>
        <div class="flex justify-end gap-2">
          <button type="button" class="rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100" on:click={() => (addMemberOpen = false)}>Cancel</button>
          <button type="button" class="rounded bg-blue-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50" disabled={!addMemberUserId} on:click={handleAddMember}>Add</button>
        </div>
      </div>
    </div>
  {/if}

  <!-- Add log modal -->
  {#if addLogOpen}
    <div class="fixed inset-0 z-50 flex items-center justify-center bg-black/40" role="button" tabindex="-1" on:click={() => (addLogOpen = false)} on:keydown={(e) => e.key === 'Escape' && (addLogOpen = false)}>
      <div class="w-full max-w-sm rounded-lg bg-white p-4 shadow-lg" on:click|stopPropagation on:keydown|stopPropagation>
        <h3 class="mb-3 text-lg font-semibold">Add log</h3>
        <label class="mb-1 block text-sm font-medium text-gray-700">Action</label>
        <input type="text" bind:value={newLogAction} class="mb-3 w-full rounded border border-gray-300 px-3 py-2 text-sm" placeholder="e.g. Updated scope" />
        <label class="mb-1 block text-sm font-medium text-gray-700">Message (optional)</label>
        <input type="text" bind:value={newLogMessage} class="mb-3 w-full rounded border border-gray-300 px-3 py-2 text-sm" placeholder="Optional details" />
        <div class="flex justify-end gap-2">
          <button type="button" class="rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100" on:click={() => (addLogOpen = false)}>Cancel</button>
          <button type="button" class="rounded bg-blue-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50" disabled={!newLogAction.trim()} on:click={handleAddLog}>Add</button>
        </div>
      </div>
    </div>
  {/if}
</CmsStudioLayout>

<script>
  import { onMount } from 'svelte';
  import CmsStudioLayout from '$lib/cms/CmsStudioLayout.svelte';
  import {
    catalogApi,
    projectApi,
    scheduledApi,
    uploadAsset,
    API_BASE,
  } from '$lib/cms/cmsApi.js';

  let level = 'catalogs';
  let catalogId = null;
  let categoryId = null;
  let productId = null;
  let catalogs = [];
  let categories = [];
  let products = [];
  let skus = [];
  let loading = false;
  let error = '';

  let modalOpen = false;
  let modalMode = 'create';
  let editId = null;
  let formName = '';
  let formDescription = '';
  let formPrice = '';
  let formStock = '';
  let formSkuCode = '';

  let addToProjectOpen = false;
  let addToProjectEntity = null;
  let projects = [];
  let selectedProjectId = null;

  let scheduleOpen = false;
  let scheduleEntity = null;
  let scheduleAt = '';
  let scheduledItems = [];
  let applyingScheduled = false;

  let imagesOpen = false;
  let imagesProductId = null;
  let productImages = [];
  let newImageAlt = '';
  let newImagePrimary = false;
  let uploadingImage = false;

  async function loadCatalogs() {
    loading = true;
    error = '';
    try {
      catalogs = await catalogApi.catalogs();
      catalogs = Array.isArray(catalogs) ? catalogs : [];
    } catch (e) {
      error = e.message || e.body || 'Failed to load catalogs';
      catalogs = [];
    } finally {
      loading = false;
    }
  }

  async function loadCategories() {
    if (catalogId == null) return;
    loading = true;
    error = '';
    try {
      categories = await catalogApi.categories(catalogId);
      categories = Array.isArray(categories) ? categories : [];
    } catch (e) {
      error = e.message || e.body || 'Failed to load categories';
      categories = [];
    } finally {
      loading = false;
    }
  }

  async function loadProducts() {
    if (categoryId == null) return;
    loading = true;
    error = '';
    try {
      products = await catalogApi.products(categoryId);
      products = Array.isArray(products) ? products : [];
    } catch (e) {
      error = e.message || e.body || 'Failed to load products';
      products = [];
    } finally {
      loading = false;
    }
  }

  async function loadSkus() {
    if (productId == null) return;
    loading = true;
    error = '';
    try {
      skus = await catalogApi.skus(productId);
      skus = Array.isArray(skus) ? skus : [];
    } catch (e) {
      error = e.message || e.body || 'Failed to load SKUs';
      skus = [];
    } finally {
      loading = false;
    }
  }

  async function loadScheduled() {
    try {
      scheduledItems = await scheduledApi.list();
      scheduledItems = Array.isArray(scheduledItems) ? scheduledItems : [];
    } catch {
      scheduledItems = [];
    }
  }

  onMount(() => {
    loadCatalogs();
    loadScheduled();
  });

  $: if (level === 'categories' && catalogId != null) loadCategories();
  $: if (level === 'products' && categoryId != null) loadProducts();
  $: if (level === 'skus' && productId != null) loadSkus();

  function handleBack() {
    if (level === 'categories') {
      level = 'catalogs';
      catalogId = null;
      categories = [];
    } else if (level === 'products') {
      level = 'categories';
      categoryId = null;
      products = [];
    } else if (level === 'skus') {
      level = 'products';
      productId = null;
      skus = [];
    }
  }

  function openCreate() {
    modalMode = 'create';
    editId = null;
    formName = '';
    formDescription = '';
    formPrice = '';
    formStock = '';
    formSkuCode = '';
    modalOpen = true;
  }

  function openEdit(item, nameKey = 'name', extra = {}) {
    modalMode = 'edit';
    editId = item.id;
    formName = item[nameKey] || '';
    formDescription = item.description ?? '';
    formPrice = item.price != null ? String(item.price) : '';
    formStock = item.stock != null ? String(item.stock) : '';
    formSkuCode = item.sku_code || '';
    modalOpen = true;
  }

  async function handleSave() {
    if (!formName.trim()) return;
    error = '';
    try {
      if (level === 'catalogs') {
        if (modalMode === 'create') await catalogApi.createCatalog({ name: formName.trim() });
        else if (editId != null) await catalogApi.updateCatalog(editId, { name: formName.trim() });
        await loadCatalogs();
      } else if (level === 'categories' && catalogId != null) {
        if (modalMode === 'create') await catalogApi.createCategory(catalogId, { name: formName.trim(), description: formDescription || undefined });
        else if (editId != null) await catalogApi.updateCategory(editId, { name: formName.trim(), description: formDescription || undefined });
        await loadCategories();
      } else if (level === 'products' && categoryId != null) {
        if (modalMode === 'create') await catalogApi.createProduct(categoryId, { name: formName.trim(), description: formDescription || undefined });
        else if (editId != null) await catalogApi.updateProduct(editId, { name: formName.trim(), description: formDescription || undefined });
        await loadProducts();
      } else if (level === 'skus' && productId != null) {
        if (modalMode === 'create') await catalogApi.createSku(productId, { sku_code: formName.trim(), price: formPrice ? parseFloat(formPrice) : undefined, stock: formStock ? parseInt(formStock, 10) : undefined });
        else if (editId != null) await catalogApi.updateSku(editId, { sku_code: formName.trim(), price: formPrice !== '' ? parseFloat(formPrice) : undefined, stock: formStock !== '' ? parseInt(formStock, 10) : undefined });
        await loadSkus();
      }
      modalOpen = false;
    } catch (e) {
      error = e.message || e.body || 'Save failed';
    }
  }

  async function handleDelete(id, label) {
    if (!confirm(`Delete "${label}"?`)) return;
    error = '';
    try {
      if (level === 'catalogs') {
        await catalogApi.deleteCatalog(id);
        await loadCatalogs();
        if (catalogId === id) { catalogId = null; level = 'catalogs'; }
      } else if (level === 'categories') {
        await catalogApi.deleteCategory(id);
        await loadCategories();
        if (categoryId === id) { categoryId = null; level = 'categories'; }
      } else if (level === 'products') {
        await catalogApi.deleteProduct(id);
        await loadProducts();
        if (productId === id) { productId = null; level = 'products'; }
      } else if (level === 'skus') {
        await catalogApi.deleteSku(id);
        await loadSkus();
      }
    } catch (e) {
      error = e.message || e.body || 'Delete failed';
    }
  }

  async function handlePublish(id) {
    error = '';
    try {
      if (level === 'catalogs') { await catalogApi.publishCatalog(id); await loadCatalogs(); }
      else if (level === 'categories') { await catalogApi.publishCategory(id); await loadCategories(); }
      else if (level === 'products') { await catalogApi.publishProduct(id); await loadProducts(); }
    } catch (e) {
      error = e.message || e.body || 'Publish failed';
    }
  }

  async function handleUnpublish(id) {
    error = '';
    try {
      if (level === 'catalogs') { await catalogApi.unpublishCatalog(id); await loadCatalogs(); }
      else if (level === 'categories') { await catalogApi.unpublishCategory(id); await loadCategories(); }
      else if (level === 'products') { await catalogApi.unpublishProduct(id); await loadProducts(); }
    } catch (e) {
      error = e.message || e.body || 'Unpublish failed';
    }
  }

  async function handleRollback(id) {
    if (!confirm('Revert to previous live version? Status will be set to draft.')) return;
    error = '';
    try {
      if (level === 'catalogs') { await catalogApi.rollbackCatalog(id); await loadCatalogs(); }
      else if (level === 'categories') { await catalogApi.rollbackCategory(id); await loadCategories(); }
      else if (level === 'products') { await catalogApi.rollbackProduct(id); await loadProducts(); }
    } catch (e) {
      error = e.message || e.body || 'Rollback failed';
    }
  }

  function entityTypeForLevel() {
    if (level === 'catalogs') return 'catalog';
    if (level === 'categories') return 'category';
    if (level === 'products') return 'product';
    return 'sku';
  }

  function openAddToProject(entityId) {
    addToProjectEntity = { entity_type: entityTypeForLevel(), entity_id: entityId };
    selectedProjectId = null;
    addToProjectOpen = true;
    projectApi.list().then((d) => (projects = Array.isArray(d) ? d : [])).catch(() => (projects = []));
  }

  async function handleAddToProject() {
    if (selectedProjectId == null || addToProjectEntity == null) return;
    error = '';
    try {
      await projectApi.addAsset(selectedProjectId, addToProjectEntity);
      addToProjectOpen = false;
      addToProjectEntity = null;
    } catch (e) {
      error = e.message || e.body || 'Add to project failed';
    }
  }

  function openSchedule(entityId) {
    const et = level === 'catalogs' ? 'catalog' : level === 'categories' ? 'category' : 'product';
    scheduleEntity = { entity_type: et, entity_id: entityId };
    const d = new Date();
    d.setMinutes(d.getMinutes() + 30);
    scheduleAt = d.toISOString().slice(0, 16);
    scheduleOpen = true;
  }

  async function handleScheduleSubmit() {
    if (!scheduleEntity || !scheduleAt) return;
    const iso = new Date(scheduleAt).toISOString();
    error = '';
    try {
      if (scheduleEntity.entity_type === 'catalog') { await catalogApi.schedulePublishCatalog(scheduleEntity.entity_id, iso); await loadCatalogs(); }
      else if (scheduleEntity.entity_type === 'category') { await catalogApi.schedulePublishCategory(scheduleEntity.entity_id, iso); await loadCategories(); }
      else { await catalogApi.schedulePublishProduct(scheduleEntity.entity_id, iso); await loadProducts(); }
      scheduleOpen = false;
      scheduleEntity = null;
      loadScheduled();
    } catch (e) {
      error = e.message || e.body || 'Schedule failed';
    }
  }

  async function handleApplyScheduled() {
    applyingScheduled = true;
    error = '';
    try {
      await scheduledApi.apply();
      await loadScheduled();
      await loadCatalogs();
      if (catalogId != null) await loadCategories();
      if (categoryId != null) await loadProducts();
    } catch (e) {
      error = e.message || e.body || 'Apply failed';
    } finally {
      applyingScheduled = false;
    }
  }

  async function openImages(pid) {
    imagesProductId = pid;
    imagesOpen = true;
    productImages = [];
    try {
      productImages = await catalogApi.getProductImages(pid);
      productImages = Array.isArray(productImages) ? productImages : [];
    } catch {
      productImages = [];
    }
  }

  async function handleUploadAndLink(ev) {
    const file = ev.target.files?.[0];
    if (!file || imagesProductId == null) return;
    error = '';
    uploadingImage = true;
    try {
      const { url } = await uploadAsset(file);
      await catalogApi.addProductImage(imagesProductId, { url, alt_text: newImageAlt || undefined, is_primary: newImagePrimary });
      productImages = await catalogApi.getProductImages(imagesProductId);
      productImages = Array.isArray(productImages) ? productImages : [];
      newImageAlt = '';
      newImagePrimary = false;
    } catch (e) {
      error = e.message || e.body || 'Upload failed';
    } finally {
      uploadingImage = false;
      ev.target.value = '';
    }
  }

  $: currentCatalog = catalogs.find((c) => c.id === catalogId);
  $: currentCategory = categories.find((c) => c.id === categoryId);
  $: currentProduct = products.find((p) => p.id === productId);
  $: title = level === 'catalogs' ? 'Catalogs' : level === 'categories' ? 'Categories' : level === 'products' ? 'Products' : 'SKUs';
  $: titleSingular = level === 'catalogs' ? 'Catalog' : level === 'categories' ? 'Category' : level === 'products' ? 'Product' : 'SKU';
</script>

<CmsStudioLayout>
  <div class="mt-4">
    <h1 class="mb-2 text-2xl font-semibold text-gray-800">Catalog Manager</h1>
    <nav class="mb-4 flex flex-wrap items-center gap-2 text-sm">
      <button type="button" class="text-blue-600 hover:underline" on:click={() => { level = 'catalogs'; catalogId = null; categoryId = null; productId = null; }}>Catalogs</button>
      {#if level !== 'catalogs' && currentCatalog}
        <span class="text-gray-400">/</span>
        <button type="button" class="text-blue-600 hover:underline" on:click={() => { level = 'categories'; categoryId = null; productId = null; }}>{currentCatalog.name}</button>
      {/if}
      {#if level !== 'catalogs' && level !== 'categories' && currentCategory}
        <span class="text-gray-400">/</span>
        <button type="button" class="text-blue-600 hover:underline" on:click={() => { level = 'products'; productId = null; }}>{currentCategory.name}</button>
      {/if}
      {#if level === 'skus' && currentProduct}
        <span class="text-gray-400">/</span>
        <span class="font-medium text-gray-800">{currentProduct.name}</span>
      {/if}
    </nav>

    {#if error}
      <p class="mb-4 rounded border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>
    {/if}

    <div class="mb-4 flex flex-wrap items-center gap-2">
      {#if level !== 'catalogs'}
        <button type="button" class="rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100" on:click={handleBack}>Back</button>
      {/if}
      <button type="button" class="rounded bg-blue-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-700" on:click={openCreate}>Add {titleSingular}</button>
    </div>

    <div class="rounded border border-gray-300 bg-white">
      {#if loading}
        <p class="p-4 text-center text-gray-500">Loading…</p>
      {:else}
        <ul class="divide-y divide-gray-200">
          {#if level === 'catalogs'}
            {#each catalogs as c}
              <li class="flex flex-wrap items-center justify-between gap-2 px-4 py-3">
                <button type="button" class="flex-1 text-left font-medium text-gray-800 hover:underline" on:click={() => { catalogId = c.id; level = 'categories'; }}>
                  {c.name}
                </button>
                <span class="rounded px-2 py-0.5 text-xs {c.status === 'published' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-700'}">{c.status || 'draft'}</span>
                <div class="flex items-center gap-1">
                  <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-100" title="Add to project" on:click|stopPropagation={() => openAddToProject(c.id)}>+ Project</button>
                  {#if c.status === 'published'}
                    <button type="button" class="rounded px-2 py-1 text-xs hover:bg-amber-100" on:click={() => handleRollback(c.id)}>Rollback</button>
                    <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-200" on:click={() => handleUnpublish(c.id)}>Unpublish</button>
                  {:else}
                    <button type="button" class="rounded px-2 py-1 text-xs hover:bg-green-100" on:click={() => handlePublish(c.id)}>Publish</button>
                    <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-200" on:click={() => openSchedule(c.id)}>Schedule</button>
                  {/if}
                  <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-100" on:click={() => openEdit(c, 'name')}>Edit</button>
                  <button type="button" class="rounded px-2 py-1 text-xs text-red-600 hover:bg-red-50" on:click={() => handleDelete(c.id, c.name)}>Delete</button>
                </div>
              </li>
            {/each}
          {:else if level === 'categories'}
            {#each categories as c}
              <li class="flex flex-wrap items-center justify-between gap-2 px-4 py-3">
                <button type="button" class="flex-1 text-left font-medium text-gray-800 hover:underline" on:click={() => { categoryId = c.id; level = 'products'; }}">
                  {c.name}
                </button>
                <span class="rounded px-2 py-0.5 text-xs {c.status === 'published' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-700'}">{c.status || 'draft'}</span>
                <div class="flex items-center gap-1">
                  <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-100" title="Add to project" on:click|stopPropagation={() => openAddToProject(c.id)}>+ Project</button>
                  {#if c.status === 'published'}
                    <button type="button" class="rounded px-2 py-1 text-xs hover:bg-amber-100" on:click={() => handleRollback(c.id)}>Rollback</button>
                    <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-200" on:click={() => handleUnpublish(c.id)}>Unpublish</button>
                  {:else}
                    <button type="button" class="rounded px-2 py-1 text-xs hover:bg-green-100" on:click={() => handlePublish(c.id)}>Publish</button>
                    <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-200" on:click={() => openSchedule(c.id)}>Schedule</button>
                  {/if}
                  <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-100" on:click={() => openEdit(c, 'name', { description: c.description })}>Edit</button>
                  <button type="button" class="rounded px-2 py-1 text-xs text-red-600 hover:bg-red-50" on:click={() => handleDelete(c.id, c.name)}>Delete</button>
                </div>
              </li>
            {/each}
          {:else if level === 'products'}
            {#each products as p}
              <li class="flex flex-wrap items-center justify-between gap-2 px-4 py-3">
                <button type="button" class="flex-1 text-left font-medium text-gray-800 hover:underline" on:click={() => { productId = p.id; level = 'skus'; }}">
                  {p.name}
                </button>
                <span class="rounded px-2 py-0.5 text-xs {p.status === 'published' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-700'}">{p.status || 'draft'}</span>
                <div class="flex items-center gap-1">
                  <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-100" title="Add to project" on:click|stopPropagation={() => openAddToProject(p.id)}>+ Project</button>
                  <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-100" title="Images" on:click|stopPropagation={() => openImages(p.id)}>Images</button>
                  {#if p.status === 'published'}
                    <button type="button" class="rounded px-2 py-1 text-xs hover:bg-amber-100" on:click={() => handleRollback(p.id)}>Rollback</button>
                    <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-200" on:click={() => handleUnpublish(p.id)}>Unpublish</button>
                  {:else}
                    <button type="button" class="rounded px-2 py-1 text-xs hover:bg-green-100" on:click={() => handlePublish(p.id)}>Publish</button>
                    <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-200" on:click={() => openSchedule(p.id)}>Schedule</button>
                  {/if}
                  <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-100" on:click={() => openEdit(p, 'name', { description: p.description })}>Edit</button>
                  <button type="button" class="rounded px-2 py-1 text-xs text-red-600 hover:bg-red-50" on:click={() => handleDelete(p.id, p.name)}>Delete</button>
                </div>
              </li>
            {/each}
          {:else}
            {#each skus as s}
              <li class="flex flex-wrap items-center justify-between gap-2 px-4 py-3">
                <span class="flex-1 font-medium text-gray-800">{s.sku_code}</span>
                <span class="text-sm text-gray-500">Price: {s.price ?? '—'} | Stock: {s.stock ?? '—'}</span>
                <div class="flex items-center gap-1">
                  <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-100" title="Add to project" on:click={() => openAddToProject(s.id)}>+ Project</button>
                  <button type="button" class="rounded px-2 py-1 text-xs hover:bg-gray-100" on:click={() => openEdit(s, 'sku_code', { price: s.price, stock: s.stock })}>Edit</button>
                  <button type="button" class="rounded px-2 py-1 text-xs text-red-600 hover:bg-red-50" on:click={() => handleDelete(s.id, s.sku_code)}>Delete</button>
                </div>
              </li>
            {/each}
          {/if}
          {#if (level === 'catalogs' && catalogs.length === 0) || (level === 'categories' && categories.length === 0) || (level === 'products' && products.length === 0) || (level === 'skus' && skus.length === 0)}
            <li class="px-4 py-3 text-gray-500">No items. Click Add to create one.</li>
          {/if}
        </ul>
      {/if}
    </div>

    <!-- Scheduled publish -->
    <div class="mt-6 rounded border border-gray-300 bg-gray-50 p-4">
      <h2 class="mb-2 font-medium text-gray-800">Scheduled publish</h2>
      {#if scheduledItems.length === 0}
        <p class="text-sm text-gray-500">No scheduled actions.</p>
      {:else}
        <ul class="mb-3 space-y-1 text-sm">
          {#each scheduledItems as s}
            <li>{s.entity_type} #{s.entity_id} → {s.action} {#if s.scheduled_at}<span class="text-gray-500">at {new Date(s.scheduled_at).toLocaleString()}</span>{/if}</li>
          {/each}
        </ul>
        <button type="button" class="rounded bg-blue-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50" disabled={applyingScheduled} on:click={handleApplyScheduled}>{applyingScheduled ? 'Applying…' : 'Apply due now'}</button>
      {/if}
    </div>
  </div>

  <!-- Create/Edit modal -->
  {#if modalOpen}
    <div class="fixed inset-0 z-50 flex items-center justify-center bg-black/40" role="button" tabindex="-1" on:click={() => (modalOpen = false)} on:keydown={(e) => e.key === 'Escape' && (modalOpen = false)}>
      <div class="w-full max-w-md rounded-lg bg-white p-4 shadow-lg" on:click|stopPropagation on:keydown|stopPropagation>
        <h3 class="mb-3 text-lg font-semibold">{modalMode === 'create' ? `New ${titleSingular}` : `Edit ${titleSingular}`}</h3>
        <label class="mb-1 block text-sm font-medium text-gray-700">{level === 'skus' ? 'SKU Code' : 'Name'}</label>
        <input type="text" bind:value={formName} class="mb-3 w-full rounded border border-gray-300 px-3 py-2" placeholder={level === 'skus' ? 'SKU code' : 'Name'} />
        {#if level === 'categories' || level === 'products'}
          <label class="mb-1 block text-sm font-medium text-gray-700">Description</label>
          <input type="text" bind:value={formDescription} class="mb-3 w-full rounded border border-gray-300 px-3 py-2" />
        {/if}
        {#if level === 'skus'}
          <label class="mb-1 block text-sm font-medium text-gray-700">Price</label>
          <input type="number" bind:value={formPrice} class="mb-3 w-full rounded border border-gray-300 px-3 py-2" />
          <label class="mb-1 block text-sm font-medium text-gray-700">Stock</label>
          <input type="number" bind:value={formStock} class="mb-3 w-full rounded border border-gray-300 px-3 py-2" />
        {/if}
        <div class="flex justify-end gap-2">
          <button type="button" class="rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100" on:click={() => (modalOpen = false)}>Cancel</button>
          <button type="button" class="rounded bg-blue-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-700" on:click={handleSave}>Save</button>
        </div>
      </div>
    </div>
  {/if}

  <!-- Add to project modal -->
  {#if addToProjectOpen}
    <div class="fixed inset-0 z-50 flex items-center justify-center bg-black/40" role="button" tabindex="-1" on:click={() => { addToProjectOpen = false; addToProjectEntity = null; }} on:keydown={(e) => e.key === 'Escape' && (addToProjectOpen = false)}>
      <div class="w-full max-w-sm rounded-lg bg-white p-4 shadow-lg" on:click|stopPropagation on:keydown|stopPropagation>
        <h3 class="mb-3 text-lg font-semibold">Add to project</h3>
        {#if addToProjectEntity}<p class="mb-2 text-sm text-gray-500">{addToProjectEntity.entity_type} #{addToProjectEntity.entity_id}</p>{/if}
        <label class="mb-1 block text-sm font-medium text-gray-700">Project</label>
        <select class="mb-3 w-full rounded border border-gray-300 px-3 py-2" bind:value={selectedProjectId}>
          <option value={null}>Select…</option>
          {#each projects as p}
            <option value={p.id}>{p.name}</option>
          {/each}
        </select>
        <div class="flex justify-end gap-2">
          <button type="button" class="rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100" on:click={() => { addToProjectOpen = false; addToProjectEntity = null; }}>Cancel</button>
          <button type="button" class="rounded bg-blue-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50" disabled={selectedProjectId == null} on:click={handleAddToProject}>Add</button>
        </div>
      </div>
    </div>
  {/if}

  <!-- Schedule modal -->
  {#if scheduleOpen}
    <div class="fixed inset-0 z-50 flex items-center justify-center bg-black/40" role="button" tabindex="-1" on:click={() => { scheduleOpen = false; scheduleEntity = null; }} on:keydown={(e) => e.key === 'Escape' && (scheduleOpen = false)}>
      <div class="w-full max-w-sm rounded-lg bg-white p-4 shadow-lg" on:click|stopPropagation on:keydown|stopPropagation>
        <h3 class="mb-3 text-lg font-semibold">Schedule publish</h3>
        {#if scheduleEntity}<p class="mb-2 text-sm text-gray-500">{scheduleEntity.entity_type} #{scheduleEntity.entity_id}</p>{/if}
        <label class="mb-1 block text-sm font-medium text-gray-700">Publish at (local time)</label>
        <input type="datetime-local" bind:value={scheduleAt} class="mb-3 w-full rounded border border-gray-300 px-3 py-2" />
        <div class="flex justify-end gap-2">
          <button type="button" class="rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100" on:click={() => { scheduleOpen = false; scheduleEntity = null; }}>Cancel</button>
          <button type="button" class="rounded bg-blue-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50" disabled={!scheduleAt || !scheduleEntity} on:click={handleScheduleSubmit}>Schedule</button>
        </div>
      </div>
    </div>
  {/if}

  <!-- Product images modal -->
  {#if imagesOpen}
    <div class="fixed inset-0 z-50 flex items-center justify-center bg-black/40" role="button" tabindex="-1" on:click={() => { imagesOpen = false; imagesProductId = null; }} on:keydown={(e) => e.key === 'Escape' && (imagesOpen = false)}>
      <div class="w-full max-w-md rounded-lg bg-white p-4 shadow-lg" on:click|stopPropagation on:keydown|stopPropagation>
        <h3 class="mb-3 text-lg font-semibold">Product images</h3>
        {#if imagesProductId != null}
          <p class="mb-2 text-sm text-gray-500">Product ID: {imagesProductId}</p>
          {#if productImages.length === 0}<p class="mb-3 text-sm text-gray-500">No images. Upload below.</p>
          {:else}
            <ul class="mb-3 space-y-2">
              {#each productImages as img}
                <li class="flex items-center gap-2">
                  <span class="text-sm">{img.alt_text || img.url}</span>
                  {#if img.url}
                    <img src={img.url.startsWith('http') ? img.url : API_BASE + img.url} alt={img.alt_text || ''} class="h-12 w-12 rounded object-cover" />
                  {/if}
                </li>
              {/each}
            </ul>
          {/if}
          <input type="text" bind:value={newImageAlt} placeholder="Alt text (optional)" class="mb-2 w-full rounded border border-gray-300 px-3 py-1.5 text-sm" />
          <select class="mb-2 w-full rounded border border-gray-300 px-3 py-1.5 text-sm" bind:value={newImagePrimary}>
            <option value={false}>Not primary</option>
            <option value={true}>Set as primary</option>
          </select>
          <label class="block">
            <span class="rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100 {uploadingImage ? 'opacity-50' : ''}">{uploadingImage ? 'Uploading…' : 'Upload & link image'}</span>
            <input type="file" accept="image/*" class="hidden" on:change={handleUploadAndLink} />
          </label>
        {/if}
        <div class="mt-3 flex justify-end">
          <button type="button" class="rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100" on:click={() => { imagesOpen = false; imagesProductId = null; }}>Close</button>
        </div>
      </div>
    </div>
  {/if}
</CmsStudioLayout>

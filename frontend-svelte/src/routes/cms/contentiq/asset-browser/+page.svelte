<script>
  import { onMount } from 'svelte';
  import CmsStudioLayout from '$lib/cms/CmsStudioLayout.svelte';
  import { cmsApi } from '$lib/cms/cmsApi.js';

  const PAGE_SIZE = 5;
  const PRODUCTS_PER_PAGE = 12;

  let stores = [];
  let selectedCatalogId = null;
  let selectedCatalogName = '';
  let categories = [];
  let activeCategoryId = null;
  let productsMap = {};
  let skuMap = {};
  let selectedSku = null;
  let selectedCategory = null;
  let promptOpen = false;
  let catPage = 1;
  let prodPageMap = {};
  let loadingStores = true;
  let loadingCategories = false;

  onMount(() => {
    cmsApi('/stores')
      .then((data) => {
        stores = data || [];
        loadingStores = false;
      })
      .catch(() => {
        stores = [];
        loadingStores = false;
      });
  });

  $: if (selectedCatalogId != null) {
    loadingCategories = true;
    cmsApi(`/catalogs/${selectedCatalogId}/categories`)
      .then((cats) => {
        categories = cats || [];
        activeCategoryId = null;
        catPage = 1;
        loadingCategories = false;
      })
      .catch(() => {
        categories = [];
        loadingCategories = false;
      });
  } else {
    categories = [];
  }

  async function selectCatalog(cat) {
    selectedCatalogId = cat.catalog_id;
    selectedCatalogName = cat.catalog_name;
  }

  async function toggleCategory(cat) {
    const catId = cat.id;
    const isSame = catId === activeCategoryId;
    activeCategoryId = isSame ? null : catId;

    if (!isSame && !productsMap[catId]) {
      try {
        const products = await cmsApi(`/categories/${catId}/products`);
        productsMap = { ...productsMap, [catId]: products };
        prodPageMap = { ...prodPageMap, [catId]: 1 };
        for (const prod of products) {
          const skus = await cmsApi(`/products/${prod.id}/skus`);
          skuMap = { ...skuMap, [prod.id]: skus };
        }
      } catch (e) {
        console.error(e);
      }
    }
  }

  $: paginatedCategories = categories.slice((catPage - 1) * PAGE_SIZE, catPage * PAGE_SIZE);
  $: catPageCount = Math.max(1, Math.ceil(categories.length / PAGE_SIZE));

  function productsForCat(cat) {
    return productsMap[cat.id] || [];
  }

  function currentProdPage(catId) {
    return prodPageMap[catId] || 1;
  }

  function setProdPage(catId, page) {
    prodPageMap = { ...prodPageMap, [catId]: page };
  }

  function paginatedProducts(cat) {
    const products = productsForCat(cat);
    const current = currentProdPage(cat.id);
    return products.slice((current - 1) * PRODUCTS_PER_PAGE, current * PRODUCTS_PER_PAGE);
  }

  function prodPageCount(cat) {
    const products = productsForCat(cat);
    return Math.max(1, Math.ceil(products.length / PRODUCTS_PER_PAGE));
  }

  function selectSku(prod) {
    selectedSku = { ...prod, skus: skuMap[prod.id] || [] };
  }

  function selectCategory(cat) {
    selectedCategory = cat;
  }
</script>

<CmsStudioLayout>
  <div class="mt-4 flex min-h-0 flex-1 flex-col overflow-hidden">
    <div class="flex flex-1 overflow-hidden rounded border border-gray-300 bg-gray-50">
      <!-- Sidebar: Catalogs -->
      <aside class="w-60 shrink-0 border-r border-gray-300 bg-white p-3">
        <h2 class="mb-3 text-lg font-semibold text-gray-800">Catalogs</h2>
        {#if loadingStores}
          <p class="text-sm text-gray-500">Loading…</p>
        {:else}
          <div class="flex flex-wrap gap-2">
            {#each stores as store}
              {#each store.catalogs || [] as cat}
                <button
                  type="button"
                  class="rounded-full border px-3 py-1 text-sm transition {selectedCatalogId === cat.catalog_id
                    ? 'border-blue-600 bg-blue-100 text-blue-800'
                    : 'border-gray-300 bg-white text-gray-700 hover:bg-gray-100'}"
                  on:click={() => selectCatalog(cat)}
                >
                  {cat.catalog_name}
                </button>
              {/each}
            {/each}
          </div>
          {#if stores.length === 0}
            <p class="text-sm text-gray-500">No stores/catalogs. Configure backend.</p>
          {/if}
        {/if}
      </aside>

      <!-- Main: Categories & Products -->
      <main class="min-w-0 flex-1 overflow-y-auto p-4">
        <div class="mb-4 flex items-center justify-between">
          <h1 class="text-xl font-semibold text-gray-800">
            {selectedCatalogName || 'Select a Catalog'}
          </h1>
          <button
            type="button"
            class="rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100"
            on:click={() => (promptOpen = true)}
          >
            Prompt & Filter
          </button>
        </div>

        {#if loadingCategories}
          <p class="text-gray-500">Loading categories…</p>
        {:else if !selectedCatalogId}
          <p class="text-gray-500">Select a catalog from the sidebar.</p>
        {:else if categories.length === 0}
          <p class="text-gray-500">No categories in this catalog.</p>
        {:else}
          {#each paginatedCategories as cat}
            <div class="mb-4 rounded border border-gray-300 bg-white">
              <button
                type="button"
                class="flex w-full items-center justify-between p-3 text-left hover:bg-gray-50"
                on:click={() => toggleCategory(cat)}
              >
                <span class="font-semibold text-gray-800" on:click|stopPropagation={() => selectCategory(cat)}>
                  {cat.name}
                </span>
                <span class="text-gray-500">{activeCategoryId === cat.id ? '▾' : '▸'}</span>
              </button>
              {#if activeCategoryId === cat.id}
                <div class="border-t border-gray-200 p-3">
                  <div class="grid grid-cols-2 gap-3 sm:grid-cols-3 md:grid-cols-4">
                    {#each paginatedProducts(cat) as prod}
                      <button
                        type="button"
                        class="rounded border border-gray-200 p-3 text-center transition hover:shadow"
                        on:click={() => selectSku(prod)}
                      >
                        <img
                          src="https://picsum.photos/seed/{prod.id}/80/80"
                          alt={prod.name}
                          class="mx-auto mb-2 h-14 w-14 rounded-full object-cover"
                        />
                        <p class="truncate font-medium text-gray-800">{prod.name}</p>
                        <p class="text-xs text-gray-500">{(skuMap[prod.id] || []).length} SKUs</p>
                      </button>
                    {/each}
                  </div>
                  <div class="mt-3 flex items-center justify-between text-sm text-gray-500">
                    <span>
                      Showing {paginatedProducts(cat).length} of {productsForCat(cat).length} products
                    </span>
                    {#if prodPageCount(cat) > 1}
                      <div class="flex gap-1">
                        {#each Array(prodPageCount(cat)) as _, i}
                          <button
                            type="button"
                            class="rounded px-2 py-1 {currentProdPage(cat.id) === i + 1
                              ? 'bg-gray-200 font-medium'
                              : 'hover:bg-gray-100'}"
                            on:click={() => setProdPage(cat.id, i + 1)}
                          >
                            {i + 1}
                          </button>
                        {/each}
                      </div>
                    {/if}
                  </div>
                </div>
              {/if}
            </div>
          {/each}

          {#if catPageCount > 1}
            <div class="mt-4 flex justify-center gap-1">
              {#each Array(catPageCount) as _, i}
                <button
                  type="button"
                  class="rounded px-3 py-1 {catPage === i + 1 ? 'bg-gray-300 font-medium' : 'hover:bg-gray-200'}"
                  on:click={() => (catPage = i + 1)}
                >
                  {i + 1}
                </button>
              {/each}
            </div>
          {/if}
        {/if}
      </main>
    </div>

    <!-- SKU Drawer -->
    {#if selectedSku}
      <div
        class="fixed inset-0 z-40 bg-black/30"
        on:click={() => (selectedSku = null)}
        on:keydown={(e) => e.key === 'Escape' && (selectedSku = null)}
        role="button"
        tabindex="-1"
      />
      <aside
        class="fixed right-0 top-0 z-50 h-full w-96 overflow-y-auto border-l border-gray-300 bg-white p-4 shadow-lg"
      >
        <div class="flex items-center justify-between">
          <h2 class="text-lg font-semibold text-gray-800">{selectedSku.name}</h2>
          <button type="button" class="text-gray-500 hover:text-gray-800" on:click={() => (selectedSku = null)}>
            ✕
          </button>
        </div>
        <hr class="my-3 border-gray-200" />
        <img
          src="https://picsum.photos/seed/{selectedSku.id}/400/200"
          alt="Product"
          class="w-full rounded-lg"
        />
        <p class="mt-3 text-sm font-medium text-gray-700">Description</p>
        <p class="text-sm text-gray-600">{selectedSku.description || '—'}</p>
        {#if selectedSku.dynamic_attributes && Object.keys(selectedSku.dynamic_attributes).length}
          <p class="mt-3 font-medium text-gray-700">Dynamic Attributes</p>
          {#each Object.entries(selectedSku.dynamic_attributes) as [key, val]}
            <p class="text-sm text-gray-600">
              {key}: {Array.isArray(val) ? val.join(', ') : val}
            </p>
          {/each}
        {/if}
        <hr class="my-3 border-gray-200" />
        <p class="font-medium text-gray-700">SKUs</p>
        <div class="mt-2 flex flex-wrap gap-2">
          {#each selectedSku.skus || [] as sku}
            <span class="rounded bg-gray-200 px-2 py-0.5 text-sm">{sku.sku_code}</span>
          {/each}
        </div>
      </aside>
    {/if}

    <!-- Category Info Drawer -->
    {#if selectedCategory}
      <div
        class="fixed inset-0 z-40 bg-black/30"
        on:click={() => (selectedCategory = null)}
        role="button"
        tabindex="-1"
      />
      <aside
        class="fixed right-0 top-0 z-50 h-full w-80 overflow-y-auto border-l border-gray-300 bg-white p-4 shadow-lg"
      >
        <div class="flex items-center justify-between">
          <h2 class="text-lg font-semibold text-gray-800">Category Info</h2>
          <button type="button" class="text-gray-500 hover:text-gray-800" on:click={() => (selectedCategory = null)}>
            ✕
          </button>
        </div>
        <hr class="my-3 border-gray-200" />
        <p class="text-sm font-medium text-gray-700">Name</p>
        <p class="text-gray-800">{selectedCategory.name}</p>
        <p class="mt-2 text-sm font-medium text-gray-700">Description</p>
        <p class="text-sm text-gray-600">{selectedCategory.description || '—'}</p>
        {#if selectedCategory.dynamic_attributes && Object.keys(selectedCategory.dynamic_attributes).length}
          <p class="mt-3 font-medium text-gray-700">Dynamic Attributes</p>
          {#each Object.entries(selectedCategory.dynamic_attributes) as [key, val]}
            <p class="text-sm text-gray-600">
              {key}: {Array.isArray(val) ? val.join(', ') : val}
            </p>
          {/each}
        {/if}
      </aside>
    {/if}

    <!-- Prompt & Filter Drawer -->
    {#if promptOpen}
      <div
        class="fixed inset-0 z-40 bg-black/30"
        on:click={() => (promptOpen = false)}
        role="button"
        tabindex="-1"
      />
      <aside
        class="fixed right-0 top-0 z-50 h-full w-80 overflow-y-auto border-l border-gray-300 bg-white p-4 shadow-lg"
      >
        <h2 class="mb-3 text-lg font-semibold text-gray-800">AI Prompt & Filters</h2>
        <textarea
          class="w-full rounded border border-gray-300 p-2 text-sm"
          rows="4"
          placeholder="Ask something like: Show me best rated summer jackets..."
        />
        <button
          type="button"
          class="mt-3 w-full rounded bg-blue-600 px-3 py-2 text-sm font-medium text-white hover:bg-blue-700"
          on:click={() => (promptOpen = false)}
        >
          Run Prompt
        </button>
      </aside>
    {/if}
  </div>
</CmsStudioLayout>

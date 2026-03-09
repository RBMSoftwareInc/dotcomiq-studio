<script>
  import { onMount } from 'svelte';
  import CmsStudioLayout from '$lib/cms/CmsStudioLayout.svelte';
  import { layoutApi } from '$lib/cms/cmsApi.js';

  let stores = [];
  let layouts = [];
  let selectedStoreId = null;
  let loading = true;
  let error = '';

  onMount(loadStores);

  async function loadStores() {
    loading = true;
    error = '';
    try {
      const data = await layoutApi.stores();
      stores = data?.stores ?? [];
    } catch (e) {
      error = e.message || e.body || 'Failed to load stores';
      stores = [];
    } finally {
      loading = false;
    }
  }

  async function selectStore(id) {
    selectedStoreId = id;
    if (id == null) {
      layouts = [];
      return;
    }
    loading = true;
    error = '';
    try {
      const data = await layoutApi.layoutsByStore(String(id));
      layouts = data?.layouts ?? [];
    } catch (e) {
      error = e.message || e.body || 'Failed to load layouts';
      layouts = [];
    } finally {
      loading = false;
    }
  }

  $: selectedStore = stores.find((s) => s.id === selectedStoreId);
</script>

<CmsStudioLayout>
  <div class="mt-4">
    <h1 class="mb-1 text-2xl font-semibold text-gray-800">Stores & Layouts</h1>
    <p class="mb-4 text-sm text-gray-600">List stores and their layouts from the layout API.</p>

    {#if error}
      <p class="mb-4 rounded border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>
    {/if}

    <nav class="mb-4 flex items-center gap-2 text-sm text-gray-600">
      <button
        type="button"
        class="hover:underline"
        on:click={() => selectStore(null)}>Stores</button>
      {#if selectedStore}
        <span>/</span>
        <span class="font-medium text-gray-800">{selectedStore.name}</span>
      {/if}
    </nav>

    {#if selectedStoreId == null}
      <div class="rounded border border-gray-300 bg-white">
        {#if loading}
          <p class="p-4 text-gray-500">Loading stores…</p>
        {:else if stores.length === 0}
          <p class="p-4 text-gray-500">No stores. Create stores via backend or seed data.</p>
        {:else}
          <ul class="divide-y divide-gray-200">
            {#each stores as s}
              <li>
                <button
                  type="button"
                  class="w-full px-4 py-3 text-left hover:bg-gray-50"
                  on:click={() => selectStore(s.id)}>
                  <span class="font-medium text-gray-800">{s.name}</span>
                  {#if s.domain || s.status}
                    <span class="ml-2 text-sm text-gray-500">{s.domain || s.status}</span>
                  {/if}
                </button>
              </li>
            {/each}
          </ul>
        {/if}
      </div>
    {:else}
      <button
        type="button"
        class="mb-4 rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100"
        on:click={() => selectStore(null)}>← Back to Stores</button>
      <div class="rounded border border-gray-300 bg-white">
        {#if loading}
          <p class="p-4 text-gray-500">Loading layouts…</p>
        {:else if layouts.length === 0}
          <p class="p-4 text-gray-500">No layouts for this store.</p>
        {:else}
          <ul class="divide-y divide-gray-200">
            {#each layouts as l}
              <li class="px-4 py-3">
                <span class="font-medium text-gray-800">{l.name}</span>
                {#if l.status}
                  <span class="ml-2 text-sm text-gray-500">{l.status}</span>
                {/if}
              </li>
            {/each}
          </ul>
        {/if}
      </div>
    {/if}
  </div>
</CmsStudioLayout>

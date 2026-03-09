<script>
  import { navSections } from '$lib/navSections';
  import Header from '$lib/Header.svelte';
  import Footer from '$lib/Footer.svelte';
  import Sidebar from '$lib/Sidebar.svelte';

  let activeCategory = navSections[0].title;
  let activeTab = navSections[0].items[0].key;

  $: selectedItem = navSections.flatMap((s) => s.items).find((i) => i.key === activeTab);
</script>

<div class="flex flex-col min-h-screen bg-white">
  <header class="flex-shrink-0 border-b border-gray-200">
    <Header />
    <div class="flex justify-center border-b border-gray-100 bg-white">
      <div class="flex gap-1 overflow-x-auto">
        {#each navSections as section, idx}
          <button
            type="button"
            class="px-4 py-2 rounded-t-lg whitespace-nowrap {activeCategory === section.title
              ? 'bg-gray-100 font-semibold text-red-600 border-b-2 border-red-600'
              : 'text-gray-600 hover:bg-gray-50'}"
            on:click={() => {
              activeCategory = section.title;
              activeTab = section.items[0].key;
            }}
          >
            {section.title}
          </button>
        {/each}
      </div>
    </div>
  </header>

  <div class="flex flex-1 min-h-0">
    <Sidebar
      {activeCategory}
      {activeTab}
      onSelectTab={(key) => (activeTab = key)}
    />
    <main class="flex-1 p-6 overflow-auto">
      <p class="text-center text-xl text-gray-500 mt-8">
        {selectedItem?.label ?? 'Welcome'} – Coming soon…
      </p>
    </main>
  </div>

  <Footer />
</div>

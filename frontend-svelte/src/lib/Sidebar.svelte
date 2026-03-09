<script>
  import { navSections } from '$lib/navSections';
  export let activeCategory = '';
  export let activeTab = '';
  export let onSelectTab = (_) => {};
  $: section = navSections.find((s) => s.title === activeCategory);
</script>

{#if section}
  <aside
    class="w-64 flex-shrink-0 mt-[113px] border-r border-gray-200 bg-white box-border"
  >
    <h3 class="px-4 py-2 font-bold text-black flex items-center">
      {section.title}
    </h3>
    <ul class="list-none p-0">
      {#each section.items as item}
        <li>
          <button
            type="button"
            class="w-full text-left px-6 py-2 block {activeTab === item.key
              ? 'text-red-600 font-bold'
              : 'text-gray-700'}"
            on:click={() => onSelectTab(item.key)}
          >
            {item.label}
          </button>
        </li>
      {/each}
    </ul>
  </aside>
{/if}

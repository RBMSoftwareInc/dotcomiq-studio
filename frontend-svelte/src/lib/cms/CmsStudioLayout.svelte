<script>
  import { goto } from '$app/navigation';
  import CmsHeader from './CmsHeader.svelte';
  import CmsFooter from './CmsFooter.svelte';
  import { getAuthUser, clearAuthUser } from '$lib/cms/cmsApi.js';

  const menuItems = [
    {
      module: 'ContentIQ',
      items: [
        { text: 'Catalog', url: '/cms/catalog' },
        { text: 'Content', url: '/cms/content' },
        { text: 'Feeds In', url: '/cms/feeds-in' },
        { text: 'Feeds Out', url: '/cms/feeds-out' },
        { text: 'Asset Explorer', url: '/cms/contentiq/asset-browser' },
      ],
    },
    {
      module: 'Project Center',
      items: [
        { text: 'Projects', url: '/cms/projects' },
        { text: 'Stores & Layouts', url: '/cms/layout' },
        { text: 'Deployments', url: '/cms/deployments' },
        { text: 'Version Control', url: '/cms/version-control' },
      ],
    },
    {
      module: 'ExperienceIQ',
      items: [
        { text: 'Facet Navigator', url: '/cms/facet-navigator' },
        { text: 'Page Architect', url: '/cms/page-architect' },
        { text: 'Smart Variants', url: '/cms/smart-variants' },
        { text: 'Campaign Flow Designer', url: '/cms/campaign-flow-designer' },
      ],
    },
    {
      module: 'EngageIQ',
      items: [
        { text: 'Segmentation', url: '/cms/segmentation' },
        { text: 'Targeting', url: '/cms/targeting' },
        { text: 'Scenarios', url: '/cms/scenarios' },
        { text: 'Analytics', url: '/cms/analytics' },
      ],
    },
    {
      module: 'Ops Control',
      items: [
        { text: 'Audit', url: '/cms/audit' },
        { text: 'Settings', url: '/cms/settings' },
        { text: 'Configurations', url: '/cms/configurations' },
      ],
    },
    {
      module: 'Access Center',
      items: [
        { text: 'Internal Users', url: '/cms/internal-users' },
        { text: 'External Users', url: '/cms/external-users' },
        { text: 'Roles', url: '/cms/roles' },
      ],
    },
    {
      module: 'Store-Front Configurator',
      items: [
        { text: 'Configurator', url: '/cms/store-frontiq' },
        { text: 'Layout Studio', url: '/cms/store-frontiq/layout-studio' },
        { text: 'Fragment Designer', url: '/cms/store-frontiq/layout-studio/fragment-designer' },
        { text: 'Blueprint Studio', url: '/cms/store-frontiq/blueprint-studio' },
        { text: 'ComposerIQ', url: '/cms/store-frontiq/composeriq' },
        { text: 'Page Editor', url: '/cms/store-frontiq/page-editor' },
      ],
    },
  ];

  function handleMenuClick(item) {
    if (item.url) goto(item.url);
    else goto(`/cms/${item.text.toLowerCase().replace(/\s+/g, '-')}`);
  }

  function handleLogout() {
    clearAuthUser();
    goto('/cms/login');
  }
</script>

<div class="flex min-h-screen flex-col">
  <CmsHeader user={getAuthUser()} onLogout={handleLogout} />

  <div class="flex flex-1 overflow-hidden" style="min-height: calc(100vh - 120px);">
    <!-- Sidebar -->
    <aside
      class="m-2 w-64 shrink-0 overflow-y-auto rounded-lg border border-gray-300 bg-gray-100 p-2 shadow"
    >
      {#each menuItems as section}
        <details class="group border-b border-gray-300 last:border-0">
          <summary
            class="flex cursor-pointer list-none items-center gap-2 py-2 font-semibold text-gray-800 hover:bg-gray-200 [&::-webkit-details-marker]:hidden"
          >
            <span class="text-gray-600">▸</span>
            {section.module}
          </summary>
          <ul class="mb-1 ml-4 list-none space-y-0.5 py-1">
            {#each section.items as item}
              <li>
                <button
                  type="button"
                  class="w-full rounded px-2 py-1 text-left text-sm text-gray-700 hover:bg-gray-200 hover:text-gray-900"
                  on:click={() => handleMenuClick(item)}
                >
                  {item.text}
                </button>
              </li>
            {/each}
          </ul>
        </details>
      {/each}
    </aside>

    <!-- Main content -->
    <main class="flex-1 overflow-y-auto bg-white p-6">
      <slot />
    </main>
  </div>

  <CmsFooter />
</div>

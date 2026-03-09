<script>
  import CmsStudioLayout from '$lib/cms/CmsStudioLayout.svelte';
</script>

<CmsStudioLayout>
  <div class="mt-4">
    <h1 class="mb-2 text-2xl font-semibold text-gray-800">Store-Front Configurator</h1>
    <p class="mb-6 text-gray-700">
      Configure storefront layout, widgets, and branding. Choose a tool below.
    </p>
    <nav class="grid gap-3 sm:grid-cols-2">
      <a
        href="/cms/store-frontiq/layout-studio"
        class="rounded-lg border border-gray-300 bg-white p-4 shadow-sm transition hover:border-gray-400 hover:shadow"
      >
        <span class="font-semibold text-gray-800">Layout Studio</span>
        <p class="mt-1 text-sm text-gray-600">Design page layouts and fragments.</p>
      </a>
      <a
        href="/cms/store-frontiq/layout-studio/fragment-designer"
        class="rounded-lg border border-gray-300 bg-white p-4 shadow-sm transition hover:border-gray-400 hover:shadow"
      >
        <span class="font-semibold text-gray-800">Fragment Designer</span>
        <p class="mt-1 text-sm text-gray-600">Edit layout fragments and widgets.</p>
      </a>
      <a
        href="/cms/store-frontiq/blueprint-studio"
        class="rounded-lg border border-gray-300 bg-white p-4 shadow-sm transition hover:border-gray-400 hover:shadow"
      >
        <span class="font-semibold text-gray-800">Blueprint Studio</span>
        <p class="mt-1 text-sm text-gray-600">Blueprint and canvas editor for pages.</p>
      </a>
      <a
        href="/cms/store-frontiq/composeriq"
        class="rounded-lg border border-gray-300 bg-white p-4 shadow-sm transition hover:border-gray-400 hover:shadow"
      >
        <span class="font-semibold text-gray-800">ComposerIQ</span>
        <p class="mt-1 text-sm text-gray-600">Compose and assemble content flows.</p>
      </a>
      <a
        href="/cms/store-frontiq/page-editor"
        class="rounded-lg border border-gray-300 bg-white p-4 shadow-sm transition hover:border-gray-400 hover:shadow"
      >
        <span class="font-semibold text-gray-800">Page Editor</span>
        <p class="mt-1 text-sm text-gray-600">Edit individual pages and preview.</p>
      </a>
    </nav>
  </div>
</CmsStudioLayout>

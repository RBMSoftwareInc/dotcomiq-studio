<script>
  import { page } from '$app/stores';
  import CmsStudioLayout from '$lib/cms/CmsStudioLayout.svelte';

  $: section = $page.params.section || '';
  $: title = section
    ? section
        .split('/')
        .map((s) => s.replace(/-/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase()))
        .join(' → ')
    : 'Section';
</script>

<CmsStudioLayout>
  <div class="mt-4">
    <h1 class="mb-2 text-2xl font-semibold text-gray-800">{title}</h1>
    <p class="text-gray-700">
      This section is available. Full UI can be ported from the original CMS components (e.g.
      ProjectEditor, DeploymentManager, AssetBrowser) as needed.
    </p>
  </div>
</CmsStudioLayout>

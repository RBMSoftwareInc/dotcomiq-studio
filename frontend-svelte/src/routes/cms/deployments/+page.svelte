<script>
  import CmsStudioLayout from '$lib/cms/CmsStudioLayout.svelte';

  let deployments = [];
  let loading = true;

  const mockDeployments = [
    { id: 1, project: 'Homepage Revamp', status: 'completed', deployedBy: 'Ravi', startedAt: '2024-05-10 10:00', completedAt: '2024-05-10 10:20' },
    { id: 2, project: 'New Collection Launch', status: 'pending', deployedBy: 'Priya', startedAt: '2024-05-12 09:45', completedAt: null },
    { id: 3, project: 'Footer Update', status: 'failed', deployedBy: 'Admin', startedAt: '2024-05-09 15:10', completedAt: '2024-05-09 15:12' },
  ];

  setTimeout(() => {
    deployments = mockDeployments;
    loading = false;
  }, 400);
</script>

<CmsStudioLayout>
  <div class="mt-4">
    <h1 class="mb-1 text-2xl font-semibold text-gray-800">Deployment Manager</h1>
    <p class="mb-4 text-sm text-gray-600">View, track, and manage deployments across all CMS projects.</p>

    {#if loading}
      <p class="text-gray-500">Loading…</p>
    {:else}
      <div class="overflow-x-auto rounded border border-gray-300">
        <table class="min-w-full text-left text-sm">
          <thead class="border-b border-gray-300 bg-gray-100">
            <tr>
              <th class="px-4 py-2 font-semibold text-gray-800">Deployment ID</th>
              <th class="px-4 py-2 font-semibold text-gray-800">Project</th>
              <th class="px-4 py-2 font-semibold text-gray-800">Status</th>
              <th class="px-4 py-2 font-semibold text-gray-800">Started At</th>
              <th class="px-4 py-2 font-semibold text-gray-800">Completed At</th>
              <th class="px-4 py-2 font-semibold text-gray-800">Deployed By</th>
              <th class="px-4 py-2 font-semibold text-gray-800">Actions</th>
            </tr>
          </thead>
          <tbody>
            {#each deployments as d}
              <tr class="border-b border-gray-200 hover:bg-gray-50">
                <td class="px-4 py-2">{d.id}</td>
                <td class="px-4 py-2">{d.project}</td>
                <td class="px-4 py-2">
                  <span
                    class="rounded px-2 py-0.5 text-xs font-medium {d.status === 'completed'
                      ? 'bg-green-100 text-green-800'
                      : d.status === 'pending'
                        ? 'bg-amber-100 text-amber-800'
                        : d.status === 'failed'
                          ? 'bg-red-100 text-red-800'
                          : 'bg-gray-100 text-gray-800'}"
                  >
                    {d.status}
                  </span>
                </td>
                <td class="px-4 py-2">{d.startedAt}</td>
                <td class="px-4 py-2">{d.completedAt ?? '—'}</td>
                <td class="px-4 py-2">{d.deployedBy}</td>
                <td class="px-4 py-2">
                  <button
                    type="button"
                    class="rounded border border-gray-400 px-2 py-1 text-xs disabled:opacity-50"
                    disabled={d.status !== 'pending'}
                  >
                    Retry
                  </button>
                </td>
              </tr>
            {/each}
          </tbody>
        </table>
      </div>
    {/if}
  </div>
</CmsStudioLayout>

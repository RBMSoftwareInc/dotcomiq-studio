<script>
  export let user = null;
  export let onLogout = () => {};
</script>

<header
  class="flex h-20 items-center justify-between border-b border-gray-200 bg-gradient-to-r from-white to-gray-200 px-4 shadow-sm"
>
  <div class="flex flex-col gap-0.5">
    <div class="flex items-center gap-2 font-bold text-gray-800">
      dotComIQ Studio
    </div>
    <p class="text-xs italic leading-tight text-gray-600">
      Content Orchestration & Release Engine — Powerful, AI-driven content deployment workspace
    </p>
  </div>
  <div class="flex items-center gap-4">
    <span class="text-sm text-gray-600">{user?.name || user?.email || (user ? `User #${user.id}` : '') || 'Hello, Admin'}</span>
    <button
      type="button"
      class="rounded border border-red-400 px-3 py-1.5 text-xs font-medium uppercase text-red-600 transition hover:border-red-600 hover:bg-red-50"
      on:click={onLogout}
    >
      Logout
    </button>
  </div>
</header>

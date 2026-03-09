<script>
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import '../../app.css';

  let mounted = false;
  onMount(() => {
    mounted = true;
  });

  // Auth disabled: browse CMS without login. Re-enable by checking getAuthUser() and redirecting to /cms/login when null.
  $: showContent = mounted;
</script>

{#if !mounted}
  <div class="flex min-h-screen items-center justify-center bg-gray-50">
    <p class="text-gray-500">Loading…</p>
  </div>
{:else}
  <div class="flex min-h-screen flex-col">
    <slot />
  </div>
{/if}

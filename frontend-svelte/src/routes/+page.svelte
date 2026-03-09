<script>
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import Header from '$lib/Header.svelte';
  import Footer from '$lib/Footer.svelte';

  // Root no longer shows Setup Wizard — go straight to dashboard
  onMount(() => {
    goto('/dashboard', { replaceState: true });
  });
</script>

<div class="min-h-screen flex flex-col bg-gray-50">
  <Header />
  <div class="flex-1 container mx-auto px-4 py-8 flex items-center justify-center">
    <p class="text-gray-500">Redirecting to dashboard…</p>
  </div>
  <Footer />
</div>

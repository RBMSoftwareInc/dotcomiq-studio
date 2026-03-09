<script>
  import { goto } from '$app/navigation';
  import Header from '$lib/Header.svelte';
  import Footer from '$lib/Footer.svelte';
</script>

<div class="min-h-screen flex flex-col bg-gray-50">
  <Header />
  <div class="flex-1 container mx-auto px-4 py-8">
    <p class="text-lg mb-4">You're in classic mode! Explore all features using the sidebar and menus.</p>
    <a href="/arena" class="text-red-600 font-medium underline">Open Arena →</a>
  </div>
  <Footer />
</div>

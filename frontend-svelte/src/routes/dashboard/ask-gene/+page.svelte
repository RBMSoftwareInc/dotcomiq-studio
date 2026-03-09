<script>
  import Header from '$lib/Header.svelte';
  import Footer from '$lib/Footer.svelte';
</script>

<div class="min-h-screen flex flex-col bg-gray-50">
  <Header />
  <div class="flex-1 container mx-auto px-4 py-8">
    <p class="text-lg text-purple-700 mb-4">🔮 Ask Gene: Our AI assistant will guide your journey!</p>
    <a href="/arena" class="text-red-600 font-medium underline">Open Arena →</a>
  </div>
  <Footer />
</div>

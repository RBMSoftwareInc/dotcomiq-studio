<script>
  import { goto } from '$app/navigation';
  import Header from '$lib/Header.svelte';
  import Footer from '$lib/Footer.svelte';
  import AIJourneyModal from '$lib/AIJourneyModal.svelte';

  let showModal = true;

  function handleSelect(mode) {
    showModal = false;
    goto(`/dashboard/${mode}`);
  }
</script>

<div class="min-h-screen flex flex-col bg-gray-50">
  <Header />
  <AIJourneyModal open={showModal} />
  <div class="flex-1 container mx-auto px-4 py-8">
    <p class="text-gray-600">
    Choose your journey above, or
    <a href="/arena" class="text-red-600 underline">go to Arena</a>, or
    <a href="/cms" class="text-red-600 underline">open CMS</a>.
  </p>
  </div>
  <Footer />
</div>

<script>
  import { goto } from '$app/navigation';
  export let open = true;

  function handleSelect(mode) {
    if (typeof localStorage !== 'undefined') {
      localStorage.setItem('journey_mode', mode);
    }
    goto(`/dashboard/${mode}`);
  }
</script>

{#if open}
  <div
    class="fixed inset-0 z-50 flex items-center justify-center bg-black/50"
    role="dialog"
    aria-modal="true"
  >
    <div class="bg-white rounded-lg shadow-xl max-w-md w-full mx-4 p-6">
      <h2 class="text-xl font-bold mb-2">🚀 Choose Your Journey</h2>
      <p class="text-gray-600 mb-4">Welcome to AI Playground</p>
      <p class="mb-4">How would you like to explore the AI Playground?</p>
      <div class="flex flex-col gap-3">
        <button
          type="button"
          class="w-full py-3 px-4 bg-red-600 text-white rounded hover:bg-red-700 font-medium"
          on:click={() => handleSelect('conventional')}
        >
          🔍 Go Conventional
        </button>
        <button
          type="button"
          class="w-full py-3 px-4 border-2 border-red-600 text-red-600 rounded hover:bg-red-50 font-medium"
          on:click={() => handleSelect('ask-gene')}
        >
          🧞 Ask Gene (AI-Powered)
        </button>
      </div>
    </div>
  </div>
{/if}

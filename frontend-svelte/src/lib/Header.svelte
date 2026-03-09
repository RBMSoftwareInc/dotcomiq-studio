<script>
  import { onMount } from 'svelte';
  let text = '';
  let phraseIndex = 0;
  let charIndex = 0;
  let isDeleting = false;
  const phrases = ['<dotComIQ Studio — Content & Commerce AI>'];

  onMount(() => {
    let cancelled = false;
    const tick = () => {
      const currentPhrase = phrases[phraseIndex];
      const delay = isDeleting ? 50 : 120;
      const updated = isDeleting
        ? currentPhrase.slice(0, charIndex - 1)
        : currentPhrase.slice(0, charIndex + 1);
      text = updated;
      if (!isDeleting && updated === currentPhrase) {
        setTimeout(() => (isDeleting = true), 1000);
      } else if (isDeleting && updated === '') {
        isDeleting = false;
        phraseIndex = (phraseIndex + 1) % phrases.length;
        charIndex = 0;
      } else {
        charIndex = updated.length;
      }
      if (!cancelled) setTimeout(tick, delay);
    };
    setTimeout(tick, 120);
    return () => (cancelled = true);
  });
</script>

<header class="bg-white shadow-sm">
  <div class="flex items-center justify-between px-4 py-3">
    <div class="flex items-center">
      <a href="/" class="flex items-center">
        <span class="text-xl font-bold text-gray-800">dotComIQ Studio</span>
      </a>
    </div>
    <nav class="flex items-center gap-4">
      <a href="/dashboard" class="text-sm font-medium text-gray-700 hover:text-gray-900">Dashboard</a>
      <a href="/cms" class="text-sm font-medium text-gray-700 hover:text-gray-900">CMS</a>
      <a href="/arena" class="text-sm font-medium text-gray-700 hover:text-gray-900">Arena</a>
    </nav>
  </div>
  <div
    class="w-full bg-white py-2 text-center font-mono text-2xl font-bold text-black min-h-[30px]"
  >
    {text}<span class="cursor-blink"></span>
  </div>
</header>

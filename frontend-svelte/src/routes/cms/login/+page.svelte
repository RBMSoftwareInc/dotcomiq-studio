<script>
  import { goto } from '$app/navigation';
  import { page } from '$app/stores';
  import CmsHeader from '$lib/cms/CmsHeader.svelte';
  import CmsFooter from '$lib/cms/CmsFooter.svelte';
  import { authApi, setAuthUser } from '$lib/cms/cmsApi.js';

  let email = '';
  let password = '';
  let message = '';
  let loading = false;

  $: returnTo = $page.url.searchParams.get('returnTo') || '/cms';

  async function handleLogin() {
    if (!email.trim() || !password) {
      message = 'Email and password are required.';
      return;
    }
    message = '';
    loading = true;
    try {
      const user = await authApi.login(email.trim(), password);
      setAuthUser(user);
      goto(returnTo, { replaceState: true });
    } catch (err) {
      let msg = err.message || 'Login failed.';
      if (err.body && typeof err.body === 'string') {
        try {
          const parsed = JSON.parse(err.body);
          if (parsed?.error) msg = parsed.error;
        } catch {
          msg = err.body;
        }
      }
      message = msg;
    } finally {
      loading = false;
    }
  }
</script>

<div class="flex min-h-screen flex-col">
  <CmsHeader />

  <div class="flex flex-1 items-center justify-center p-6" style="min-height: calc(100vh - 120px);">
    <div class="w-full max-w-md rounded-lg border border-gray-300 bg-gray-50 p-6 shadow">
      <h1 class="mb-1 text-center text-xl font-bold text-gray-800">Login to .comIQ Studio</h1>
      <p class="mb-4 text-center text-sm text-gray-600">Sign in to manage catalogs and projects.</p>

      <label class="mb-2 block text-sm font-medium text-gray-700">Email</label>
      <input
        type="email"
        bind:value={email}
        class="mb-4 w-full rounded border border-gray-300 px-3 py-2 text-gray-800 focus:border-gray-600 focus:outline-none focus:ring-1"
        placeholder="Email"
        disabled={loading}
      />

      <label class="mb-2 block text-sm font-medium text-gray-700">Password</label>
      <input
        type="password"
        bind:value={password}
        class="mb-4 w-full rounded border border-gray-300 px-3 py-2 text-gray-800 focus:border-gray-600 focus:outline-none focus:ring-1"
        placeholder="Password"
        disabled={loading}
      />

      <button
        type="button"
        class="w-full rounded border border-red-400 px-4 py-2 text-sm font-medium uppercase text-red-600 transition hover:bg-red-50 hover:border-red-600 disabled:opacity-50"
        on:click={handleLogin}
        disabled={loading}
      >
        {loading ? 'Signing in…' : 'Sign in'}
      </button>

      {#if message}
        <p
          class="mt-4 text-center text-sm {message.includes('Invalid') || message.includes('failed') || message.includes('error')
            ? 'text-red-600'
            : 'text-green-600'}"
        >
          {message}
        </p>
      {/if}
    </div>
  </div>

  <CmsFooter />
</div>

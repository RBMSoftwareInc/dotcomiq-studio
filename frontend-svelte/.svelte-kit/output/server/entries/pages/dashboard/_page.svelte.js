import { c as create_ssr_component, v as validate_component } from "../../../chunks/ssr.js";
import "@sveltejs/kit/internal";
import "../../../chunks/exports.js";
import "../../../chunks/utils.js";
import "@sveltejs/kit/internal/server";
import "../../../chunks/state.svelte.js";
import { H as Header, F as Footer } from "../../../chunks/Footer.js";
const AIJourneyModal = create_ssr_component(($$result, $$props, $$bindings, slots) => {
  let { open = true } = $$props;
  if ($$props.open === void 0 && $$bindings.open && open !== void 0) $$bindings.open(open);
  return `${open ? `<div class="fixed inset-0 z-50 flex items-center justify-center bg-black/50" role="dialog" aria-modal="true"><div class="bg-white rounded-lg shadow-xl max-w-md w-full mx-4 p-6"><h2 class="text-xl font-bold mb-2" data-svelte-h="svelte-vzaun7">🚀 Choose Your Journey</h2> <p class="text-gray-600 mb-4" data-svelte-h="svelte-1hb97cv">Welcome to AI Playground</p> <p class="mb-4" data-svelte-h="svelte-jyuvov">How would you like to explore the AI Playground?</p> <div class="flex flex-col gap-3"><button type="button" class="w-full py-3 px-4 bg-red-600 text-white rounded hover:bg-red-700 font-medium" data-svelte-h="svelte-1szxtg6">🔍 Go Conventional</button> <button type="button" class="w-full py-3 px-4 border-2 border-red-600 text-red-600 rounded hover:bg-red-50 font-medium" data-svelte-h="svelte-te2yy0">🧞 Ask Gene (AI-Powered)</button></div></div></div>` : ``}`;
});
const Page = create_ssr_component(($$result, $$props, $$bindings, slots) => {
  let showModal = true;
  return `<div class="min-h-screen flex flex-col bg-gray-50">${validate_component(Header, "Header").$$render($$result, {}, {}, {})} ${validate_component(AIJourneyModal, "AIJourneyModal").$$render($$result, { open: showModal }, {}, {})} <div class="flex-1 container mx-auto px-4 py-8" data-svelte-h="svelte-1x0h5tz"><p class="text-gray-600">Choose your journey above, or <a href="/arena" class="text-red-600 underline">go to Arena</a>.</p></div> ${validate_component(Footer, "Footer").$$render($$result, {}, {}, {})}</div>`;
});
export {
  Page as default
};

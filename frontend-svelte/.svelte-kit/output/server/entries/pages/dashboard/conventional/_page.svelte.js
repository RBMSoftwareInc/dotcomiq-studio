import { c as create_ssr_component, v as validate_component } from "../../../../chunks/ssr.js";
import "@sveltejs/kit/internal";
import "../../../../chunks/exports.js";
import "../../../../chunks/utils.js";
import "@sveltejs/kit/internal/server";
import "../../../../chunks/state.svelte.js";
import { H as Header, F as Footer } from "../../../../chunks/Footer.js";
const Page = create_ssr_component(($$result, $$props, $$bindings, slots) => {
  return `<div class="min-h-screen flex flex-col bg-gray-50">${validate_component(Header, "Header").$$render($$result, {}, {}, {})} <div class="flex-1 container mx-auto px-4 py-8" data-svelte-h="svelte-cd5u17"><p class="text-lg mb-4">You&#39;re in classic mode! Explore all features using the sidebar and menus.</p> <a href="/arena" class="text-red-600 font-medium underline">Open Arena →</a></div> ${validate_component(Footer, "Footer").$$render($$result, {}, {}, {})}</div>`;
});
export {
  Page as default
};

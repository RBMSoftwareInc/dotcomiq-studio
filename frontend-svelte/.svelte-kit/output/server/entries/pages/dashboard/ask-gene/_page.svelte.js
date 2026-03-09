import { c as create_ssr_component, v as validate_component } from "../../../../chunks/ssr.js";
import { H as Header, F as Footer } from "../../../../chunks/Footer.js";
const Page = create_ssr_component(($$result, $$props, $$bindings, slots) => {
  return `<div class="min-h-screen flex flex-col bg-gray-50">${validate_component(Header, "Header").$$render($$result, {}, {}, {})} <div class="flex-1 container mx-auto px-4 py-8" data-svelte-h="svelte-195n3fj"><p class="text-lg text-purple-700 mb-4">🔮 Ask Gene: Our AI assistant will guide your journey!</p> <a href="/arena" class="text-red-600 font-medium underline">Open Arena →</a></div> ${validate_component(Footer, "Footer").$$render($$result, {}, {}, {})}</div>`;
});
export {
  Page as default
};

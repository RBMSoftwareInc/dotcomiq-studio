import { c as create_ssr_component, v as validate_component, d as each, f as add_attribute, e as escape } from "../../chunks/ssr.js";
import "@sveltejs/kit/internal";
import "../../chunks/exports.js";
import "../../chunks/utils.js";
import "@sveltejs/kit/internal/server";
import "../../chunks/state.svelte.js";
import { H as Header, F as Footer } from "../../chunks/Footer.js";
const Page = create_ssr_component(($$result, $$props, $$bindings, slots) => {
  const steps = [
    "User Information",
    "Store Type",
    "Country & Currency",
    "Delivery Profile",
    "Product Size Profile",
    "AI Goal Preferences",
    "Review & Finish"
  ];
  let activeStep = 0;
  let formData = {
    name: "",
    email: "",
    company: ""
  };
  return `<div class="min-h-screen flex flex-col bg-gray-50">${validate_component(Header, "Header").$$render($$result, {}, {}, {})} <div class="flex-1 container mx-auto px-4 py-8 max-w-3xl"><h1 class="text-2xl font-bold mb-6" data-svelte-h="svelte-in6xm6">Setup Wizard</h1> <div class="mb-6">${each(steps, (step, i) => {
    return `<span class="${"text-sm " + escape(
      i <= activeStep ? "text-red-600 font-medium" : "text-gray-400",
      true
    )}">${escape(i + 1)}. ${escape(step)}${escape(i < steps.length - 1 ? " → " : "")} </span>`;
  })}</div> <div class="bg-white rounded-lg shadow p-6 mb-6">${`<div class="space-y-4"><div><label class="block text-sm font-medium mb-1" data-svelte-h="svelte-mgzi37">Name</label> <input type="text" class="w-full px-3 py-2 border rounded"${add_attribute("value", formData.name, 0)}></div> <div><label class="block text-sm font-medium mb-1" data-svelte-h="svelte-1k6eiro">Email</label> <input type="email" class="w-full px-3 py-2 border rounded"${add_attribute("value", formData.email, 0)}></div> <div><label class="block text-sm font-medium mb-1" data-svelte-h="svelte-1wlx0cd">Company</label> <input type="text" class="w-full px-3 py-2 border rounded"${add_attribute("value", formData.company, 0)}></div></div>`}</div> ${``} ${``} <div class="flex gap-4"><button type="button" class="px-4 py-2 border border-gray-300 rounded hover:bg-gray-50 disabled:opacity-50" ${"disabled"}>Back</button> <button type="button" class="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 disabled:opacity-50" ${""}>${escape(activeStep === steps.length - 1 ? "Finish" : "Next")}</button></div></div> ${validate_component(Footer, "Footer").$$render($$result, {}, {}, {})}</div>`;
});
export {
  Page as default
};

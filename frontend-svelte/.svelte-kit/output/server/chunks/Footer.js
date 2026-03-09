import { c as create_ssr_component, e as escape } from "./ssr.js";
const Header = create_ssr_component(($$result, $$props, $$bindings, slots) => {
  let text = "";
  return `<header class="bg-white shadow-sm"><div class="flex items-center px-4 py-3" data-svelte-h="svelte-gfb2nt"><img src="/images/rbm-logo.svg" alt="RBM AI Playground" class="h-10 mr-3"> <span class="text-2xl font-bold text-red-600">rbm software</span></div> <div class="w-full bg-white py-2 text-center font-mono text-2xl font-bold text-black min-h-[30px]">${escape(text)}<span class="cursor-blink"></span></div></header>`;
});
const Footer = create_ssr_component(($$result, $$props, $$bindings, slots) => {
  return `<footer class="bg-[#111] text-white px-4 sm:px-6 pt-6 pb-4 mt-12 flex flex-col sm:flex-row justify-between gap-6 flex-wrap" data-svelte-h="svelte-1vtrzbe"><div><p class="font-bold mb-2">About Us</p> <a href="#" class="block text-sm mb-1 hover:underline">Company</a> <a href="#" class="block text-sm mb-1 hover:underline">Services</a> <a href="#" class="block text-sm mb-1 hover:underline">Expertise</a> <a href="#" class="block text-sm mb-1 hover:underline">Contact</a></div> <div><p class="font-bold mb-2">For You</p> <a href="#" class="block text-sm mb-1 hover:underline">Resources</a> <a href="#" class="block text-sm mb-1 hover:underline">FAQs</a> <a href="#" class="block text-sm mb-1 hover:underline">Terms</a> <a href="#" class="block text-sm mb-1 hover:underline">Privacy</a></div> <div><p class="font-bold mb-2">Follow Us</p> <div class="flex gap-2"><a href="#" class="text-white hover:opacity-80">Facebook</a> <a href="#" class="text-white hover:opacity-80">LinkedIn</a></div></div> <div class="w-full mt-6 pt-4 border-t border-gray-700 flex flex-col sm:flex-row items-center justify-between gap-2"><p class="text-xs text-gray-500">©2025 RBM Software Inc. • All Rights Reserved</p> <img src="/images/rbm-logo.svg" alt="RBM Logo" class="h-8 invert sm:ml-auto"></div></footer>`;
});
export {
  Footer as F,
  Header as H
};

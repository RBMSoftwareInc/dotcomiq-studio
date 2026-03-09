import { c as create_ssr_component, e as escape, d as each, f as add_attribute, v as validate_component, m as missing_component } from "../../../chunks/ssr.js";
import { H as Header, F as Footer } from "../../../chunks/Footer.js";
const __vite_import_meta_env__ = {};
const API_BASE = typeof __vite_import_meta_env__ !== "undefined" && __vite_import_meta_env__?.VITE_API_BASE ? void 0 : "";
const navSections = [
  {
    title: "Product Discovery",
    items: [
      { key: "nlp", label: "Smart Search (NLP)" },
      { key: "vss", label: "Visual Similarity Search" },
      { key: "bundle", label: "Bundle & Outfit Suggestions" }
    ]
  },
  {
    title: "Logistics & Operations",
    items: [
      { key: "eta", label: "ETA Prediction" },
      { key: "delay", label: "Order Delay Forecast" },
      { key: "inventory", label: "Inventory Reordering" }
    ]
  },
  {
    title: "Personalization",
    items: [
      { key: "personalization", label: "Real-Time Personalization" },
      { key: "chat", label: "AI Chat Assistant" },
      { key: "voice", label: "Voice Search" }
    ]
  },
  {
    title: "Pricing & Fraud",
    items: [
      { key: "pricing", label: "Dynamic Pricing" },
      { key: "fraud", label: "Fraud Detection" },
      { key: "coupon", label: "Coupon Abuse Detection" }
    ]
  },
  {
    title: "Marketing Intelligence",
    items: [
      { key: "churn", label: "Churn Prediction" },
      { key: "segmentation", label: "Customer Segmentation" },
      { key: "subject", label: "Email Subject Line Generator" }
    ]
  },
  {
    title: "Product Intelligence",
    items: [
      { key: "variant", label: "Variant Assignment" },
      { key: "categorization", label: "Auto Categorization" },
      { key: "sentiment", label: "Review Sentiment Analysis" },
      { key: "descriptions", label: "Title & Description Generator" }
    ]
  },
  {
    title: "Creative & AR Tools",
    items: [
      { key: "remover", label: "AI Background Remover" },
      { key: "upscaler", label: "Image Enhancer/Upscaler" },
      { key: "tryon", label: "AI Try-On (AR)" }
    ]
  },
  {
    title: "Gamification",
    items: [
      { key: "quiz", label: "Product Match Quiz" },
      { key: "spin", label: "Gamified Spin-to-Win" }
    ]
  },
  {
    title: "Analytics & Insights",
    items: [
      { key: "forecast", label: "Sales Forecasting" },
      { key: "timing", label: "Best Launch Timing" },
      { key: "abtest", label: "A/B Test Analyzer" }
    ]
  }
];
const Sidebar = create_ssr_component(($$result, $$props, $$bindings, slots) => {
  let section;
  let { activeCategory = "" } = $$props;
  let { activeTab = "" } = $$props;
  let { onSelectTab = (_) => {
  } } = $$props;
  if ($$props.activeCategory === void 0 && $$bindings.activeCategory && activeCategory !== void 0) $$bindings.activeCategory(activeCategory);
  if ($$props.activeTab === void 0 && $$bindings.activeTab && activeTab !== void 0) $$bindings.activeTab(activeTab);
  if ($$props.onSelectTab === void 0 && $$bindings.onSelectTab && onSelectTab !== void 0) $$bindings.onSelectTab(onSelectTab);
  section = navSections.find((s) => s.title === activeCategory);
  return `${section ? `<aside class="w-64 flex-shrink-0 mt-[113px] border-r border-gray-200 bg-white box-border"><h3 class="px-4 py-2 font-bold text-black flex items-center">${escape(section.title)}</h3> <ul class="list-none p-0">${each(section.items, (item) => {
    return `<li><button type="button" class="${"w-full text-left px-6 py-2 block " + escape(
      activeTab === item.key ? "text-red-600 font-bold" : "text-gray-700",
      true
    )}">${escape(item.label)}</button> </li>`;
  })}</ul></aside>` : ``}`;
});
const ETAPage = create_ssr_component(($$result, $$props, $$bindings, slots) => {
  let formData = {
    distance_km: 100,
    carrier_speed: 60,
    weight_kg: 2
  };
  const cities = ["Delhi", "Bangalore", "Hyderabad", "Mumbai"];
  const carriers = ["BlueDart", "Delhivery", "FedEx", "EcomExpress"];
  const weather = ["Clear", "Rainy", "Foggy", "Stormy"];
  return `<div><div class="flex gap-2 border-b border-gray-200 mb-4 overflow-x-auto"><button type="button" class="${"px-4 py-2 rounded-t " + escape("bg-gray-200 font-bold", true)}">📝 Form</button> <button type="button" class="${"px-4 py-2 rounded-t " + escape("", true)}">📊 Result</button></div> ${`<div class="max-w-xl space-y-4"><div class="grid grid-cols-1 sm:grid-cols-2 gap-4"><div><label class="block text-sm font-medium mb-1" data-svelte-h="svelte-1inmhm2">Distance (km)</label> <input type="number" class="w-full px-3 py-2 border rounded"${add_attribute("value", formData.distance_km, 0)}></div> <div><label class="block text-sm font-medium mb-1" data-svelte-h="svelte-17hsymj">Carrier Speed (km/h)</label> <input type="number" class="w-full px-3 py-2 border rounded"${add_attribute("value", formData.carrier_speed, 0)}></div> <div><label class="block text-sm font-medium mb-1" data-svelte-h="svelte-11az0pr">Weight (kg)</label> <input type="number" step="0.1" class="w-full px-3 py-2 border rounded"${add_attribute("value", formData.weight_kg, 0)}></div> <div><label class="block text-sm font-medium mb-1" data-svelte-h="svelte-g29cej">Origin City</label> <select class="w-full px-3 py-2 border rounded">${each(cities, (c) => {
    return `<option${add_attribute("value", c, 0)}>${escape(c)}</option>`;
  })}</select></div> <div><label class="block text-sm font-medium mb-1" data-svelte-h="svelte-1nn05w7">Destination City</label> <select class="w-full px-3 py-2 border rounded">${each(cities, (c) => {
    return `<option${add_attribute("value", c, 0)}>${escape(c)}</option>`;
  })}</select></div> <div><label class="block text-sm font-medium mb-1" data-svelte-h="svelte-8imvcg">Carrier</label> <select class="w-full px-3 py-2 border rounded">${each(carriers, (c) => {
    return `<option${add_attribute("value", c, 0)}>${escape(c)}</option>`;
  })}</select></div> <div><label class="block text-sm font-medium mb-1" data-svelte-h="svelte-87sie0">Weather</label> <select class="w-full px-3 py-2 border rounded">${each(weather, (w) => {
    return `<option${add_attribute("value", w, 0)}>${escape(w)}</option>`;
  })}</select></div></div> <button type="button" class="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 disabled:opacity-50" ${""}>${escape("Predict ETA")}</button></div>`}</div>`;
});
const VariantPage = create_ssr_component(($$result, $$props, $$bindings, slots) => {
  let formData = {
    num_clicks: 8,
    session_time_minutes: 6.5
  };
  const segments = ["premium", "regular", "business", "new_user"];
  const times = ["morning", "afternoon", "evening", "night"];
  const devices = ["mobile", "desktop", "tablet"];
  const genders = ["male", "female", "other"];
  const browsers = ["Chrome", "Firefox", "Safari", "Edge"];
  const platforms = ["Android", "iOS", "Windows", "macOS"];
  const locations = ["Delhi", "Mumbai", "Bangalore", "Hyderabad"];
  return `<div class="max-w-2xl mx-auto mt-8 bg-white p-8 rounded-lg shadow-xl"><h2 class="text-2xl font-bold text-purple-700 mb-6" data-svelte-h="svelte-1b01txh">🎯 Variant Recommendation</h2> <div class="grid grid-cols-1 gap-4"><div><label class="block mb-1" data-svelte-h="svelte-ncqv9q">Customer segment</label> <select class="w-full px-4 py-2 border rounded">${each(segments, (s) => {
    return `<option${add_attribute("value", s, 0)}>${escape(s)}</option>`;
  })}</select></div> <div><label class="block mb-1" data-svelte-h="svelte-qkqsbn">Time of day</label> <select class="w-full px-4 py-2 border rounded">${each(times, (t) => {
    return `<option${add_attribute("value", t, 0)}>${escape(t)}</option>`;
  })}</select></div> <div><label class="block mb-1" data-svelte-h="svelte-iogakd">Device type</label> <select class="w-full px-4 py-2 border rounded">${each(devices, (d) => {
    return `<option${add_attribute("value", d, 0)}>${escape(d)}</option>`;
  })}</select></div> <div><label class="block mb-1" data-svelte-h="svelte-1fkr0cy">Gender</label> <select class="w-full px-4 py-2 border rounded">${each(genders, (g) => {
    return `<option${add_attribute("value", g, 0)}>${escape(g)}</option>`;
  })}</select></div> <div><label class="block mb-1" data-svelte-h="svelte-1nzk397">Browser</label> <select class="w-full px-4 py-2 border rounded">${each(browsers, (b) => {
    return `<option${add_attribute("value", b, 0)}>${escape(b)}</option>`;
  })}</select></div> <div><label class="block mb-1" data-svelte-h="svelte-1jcxjbc">Platform</label> <select class="w-full px-4 py-2 border rounded">${each(platforms, (p) => {
    return `<option${add_attribute("value", p, 0)}>${escape(p)}</option>`;
  })}</select></div> <div><label class="block mb-1" data-svelte-h="svelte-1184xno">Location</label> <select class="w-full px-4 py-2 border rounded">${each(locations, (l) => {
    return `<option${add_attribute("value", l, 0)}>${escape(l)}</option>`;
  })}</select></div> <div><label class="block mb-1" data-svelte-h="svelte-1rderxk">Number of Clicks</label> <input type="number" class="w-full px-4 py-2 border rounded"${add_attribute("value", formData.num_clicks, 0)}></div> <div><label class="block mb-1" data-svelte-h="svelte-15o99ti">Session Time (minutes)</label> <input type="number" step="0.1" class="w-full px-4 py-2 border rounded"${add_attribute("value", formData.session_time_minutes, 0)}></div> <button type="button" class="mt-4 px-4 py-2 bg-purple-600 text-white rounded hover:bg-purple-700 font-semibold" data-svelte-h="svelte-1312hl3">🎁 Recommend Variant</button> ${``}</div></div>`;
});
const VSSPage = create_ssr_component(($$result, $$props, $$bindings, slots) => {
  let results = [];
  return `<div class="bg-white p-8 rounded-lg shadow-xl max-w-2xl mx-auto"><h2 class="text-2xl font-bold text-yellow-600 mb-6" data-svelte-h="svelte-5ftiv8">🖼️ Visual Similarity Search</h2> <input type="file" accept="image/*" class="mb-4 block w-full text-sm"> <button type="button" class="px-4 py-2 bg-yellow-500 text-white rounded hover:bg-yellow-600 disabled:opacity-50" ${"disabled"}>${escape("🔍 Search Similar")}</button> <div class="mt-6 grid grid-cols-2 gap-4">${each(results, (item) => {
    return `<div class="border rounded overflow-hidden"><img src="${escape(API_BASE, true) + "/" + escape(item.filepath, true)}"${add_attribute("alt", item.filename, 0)} class="w-full h-32 object-cover"> <p class="text-xs p-2">Score: ${escape(item.score?.toFixed(2) ?? "—")}</p> </div>`;
  })}</div></div>`;
});
const FraudPage = create_ssr_component(($$result, $$props, $$bindings, slots) => {
  let formData = {
    transaction_amount: 1500,
    user_age: 32
  };
  return `<div class="bg-white p-8 rounded-lg shadow-xl max-w-2xl mx-auto"><h2 class="text-2xl font-bold text-red-600 mb-6" data-svelte-h="svelte-1g3bfqk">🕵️ Fraud Detection</h2> <div class="grid grid-cols-1 md:grid-cols-2 gap-4"><div><label class="block mb-1" data-svelte-h="svelte-ap2jk7">Transaction Amount</label> <input type="number" class="w-full px-4 py-2 border rounded focus:ring-2 ring-red-400"${add_attribute("value", formData.transaction_amount, 0)}></div> <div><label class="block mb-1" data-svelte-h="svelte-1jv3ww7">User Age</label> <input type="number" class="w-full px-4 py-2 border rounded focus:ring-2 ring-red-400"${add_attribute("value", formData.user_age, 0)}></div> <div><label class="block mb-1" data-svelte-h="svelte-1ho4yal">Device Type</label> <select class="w-full px-4 py-2 border rounded"><option value="mobile" data-svelte-h="svelte-87cmp6">Mobile</option><option value="desktop" data-svelte-h="svelte-olf7t6">Desktop</option><option value="tablet" data-svelte-h="svelte-12mgv2">Tablet</option></select></div> <div><label class="block mb-1" data-svelte-h="svelte-heyinl">Location Match</label> <select class="w-full px-4 py-2 border rounded"><option value="yes" data-svelte-h="svelte-y2mbp4">Yes</option><option value="no" data-svelte-h="svelte-u9l2ja">No</option></select></div></div> <button type="button" class="mt-6 w-full py-2 bg-red-600 text-white rounded font-semibold hover:bg-red-700 disabled:opacity-50" ${""}>🚨 Detect Fraud</button> ${``} ${``}</div>`;
});
const Page = create_ssr_component(($$result, $$props, $$bindings, slots) => {
  let selectedItem;
  let ContentComponent;
  let activeCategory = navSections[0].title;
  let activeTab = navSections[0].items[0].key;
  navSections.find((s) => s.title === activeCategory);
  selectedItem = navSections.flatMap((s) => s.items).find((i) => i.key === activeTab);
  ContentComponent = (() => {
    switch (activeTab) {
      case "eta":
        return ETAPage;
      case "variant":
        return VariantPage;
      case "vss":
        return VSSPage;
      case "fraud":
        return FraudPage;
      default:
        return null;
    }
  })();
  return `<div class="flex flex-col min-h-screen bg-white"><header class="flex-shrink-0 border-b border-gray-200">${validate_component(Header, "Header").$$render($$result, {}, {}, {})} <div class="flex justify-center border-b border-gray-100 bg-white"><div class="flex gap-1 overflow-x-auto">${each(navSections, (section, idx) => {
    return `<button type="button" class="${"px-4 py-2 rounded-t-lg whitespace-nowrap " + escape(
      activeCategory === section.title ? "bg-gray-100 font-semibold text-red-600 border-b-2 border-red-600" : "text-gray-600 hover:bg-gray-50",
      true
    )}">${escape(section.title)} </button>`;
  })}</div></div></header> <div class="flex flex-1 min-h-0">${validate_component(Sidebar, "Sidebar").$$render(
    $$result,
    {
      activeCategory,
      activeTab,
      onSelectTab: (key) => activeTab = key
    },
    {},
    {}
  )} <main class="flex-1 p-6 overflow-auto">${ContentComponent ? `${validate_component(ContentComponent || missing_component, "svelte:component").$$render($$result, {}, {}, {})}` : `<p class="text-center text-xl text-gray-500 mt-8">${escape(selectedItem?.label ?? "Welcome")} – Coming soon…</p>`}</main></div> ${validate_component(Footer, "Footer").$$render($$result, {}, {}, {})}</div>`;
});
export {
  Page as default
};

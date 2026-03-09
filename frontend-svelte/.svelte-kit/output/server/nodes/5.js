

export const index = 5;
let component_cache;
export const component = async () => component_cache ??= (await import('../entries/pages/dashboard/ask-gene/_page.svelte.js')).default;
export const imports = ["_app/immutable/nodes/5.BPOMZ2_e.js","_app/immutable/chunks/BbRlVqA0.js","_app/immutable/chunks/BC0NNt9C.js","_app/immutable/chunks/CT4ZZ49E.js"];
export const stylesheets = [];
export const fonts = [];

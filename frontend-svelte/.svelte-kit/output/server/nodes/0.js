

export const index = 0;
let component_cache;
export const component = async () => component_cache ??= (await import('../entries/pages/_layout.svelte.js')).default;
export const imports = ["_app/immutable/nodes/0.Cdu57PIe.js","_app/immutable/chunks/BbRlVqA0.js","_app/immutable/chunks/BC0NNt9C.js"];
export const stylesheets = ["_app/immutable/assets/0.CO5mpHZ-.css"];
export const fonts = [];

export { matchers } from './matchers.js';

export const nodes = [
	() => import('./nodes/0'),
	() => import('./nodes/1'),
	() => import('./nodes/2'),
	() => import('./nodes/3'),
	() => import('./nodes/4'),
	() => import('./nodes/5'),
	() => import('./nodes/6'),
	() => import('./nodes/7'),
	() => import('./nodes/8'),
	() => import('./nodes/9'),
	() => import('./nodes/10'),
	() => import('./nodes/11'),
	() => import('./nodes/12'),
	() => import('./nodes/13'),
	() => import('./nodes/14'),
	() => import('./nodes/15'),
	() => import('./nodes/16'),
	() => import('./nodes/17'),
	() => import('./nodes/18'),
	() => import('./nodes/19'),
	() => import('./nodes/20')
];

export const server_loads = [];

export const dictionary = {
		"/": [3],
		"/arena": [4],
		"/cms": [5,[2]],
		"/cms/catalog": [7,[2]],
		"/cms/contentiq/asset-browser": [8,[2]],
		"/cms/deployments": [9,[2]],
		"/cms/login": [10,[2]],
		"/cms/projects": [11,[2]],
		"/cms/store-frontiq": [12,[2]],
		"/cms/store-frontiq/blueprint-studio": [13,[2]],
		"/cms/store-frontiq/composeriq": [14,[2]],
		"/cms/store-frontiq/layout-studio": [15,[2]],
		"/cms/store-frontiq/layout-studio/fragment-designer": [16,[2]],
		"/cms/store-frontiq/page-editor": [17,[2]],
		"/cms/[...section]": [6,[2]],
		"/dashboard": [18],
		"/dashboard/ask-gene": [19],
		"/dashboard/conventional": [20]
	};

export const hooks = {
	handleError: (({ error }) => { console.error(error) }),
	
	reroute: (() => {}),
	transport: {}
};

export const decoders = Object.fromEntries(Object.entries(hooks.transport).map(([k, v]) => [k, v.decode]));
export const encoders = Object.fromEntries(Object.entries(hooks.transport).map(([k, v]) => [k, v.encode]));

export const hash = false;

export const decode = (type, value) => decoders[type](value);

export { default as root } from '../root.svelte';
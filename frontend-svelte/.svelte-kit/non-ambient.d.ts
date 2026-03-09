
// this file is generated — do not edit it


declare module "svelte/elements" {
	export interface HTMLAttributes<T> {
		'data-sveltekit-keepfocus'?: true | '' | 'off' | undefined | null;
		'data-sveltekit-noscroll'?: true | '' | 'off' | undefined | null;
		'data-sveltekit-preload-code'?:
			| true
			| ''
			| 'eager'
			| 'viewport'
			| 'hover'
			| 'tap'
			| 'off'
			| undefined
			| null;
		'data-sveltekit-preload-data'?: true | '' | 'hover' | 'tap' | 'off' | undefined | null;
		'data-sveltekit-reload'?: true | '' | 'off' | undefined | null;
		'data-sveltekit-replacestate'?: true | '' | 'off' | undefined | null;
	}
}

export {};


declare module "$app/types" {
	export interface AppTypes {
		RouteId(): "/" | "/arena" | "/cms" | "/cms/catalog" | "/cms/contentiq" | "/cms/contentiq/asset-browser" | "/cms/deployments" | "/cms/login" | "/cms/projects" | "/cms/store-frontiq" | "/cms/store-frontiq/blueprint-studio" | "/cms/store-frontiq/composeriq" | "/cms/store-frontiq/layout-studio" | "/cms/store-frontiq/layout-studio/fragment-designer" | "/cms/store-frontiq/page-editor" | "/cms/[...section]" | "/dashboard" | "/dashboard/ask-gene" | "/dashboard/conventional";
		RouteParams(): {
			"/cms/[...section]": { section: string }
		};
		LayoutParams(): {
			"/": { section?: string };
			"/arena": Record<string, never>;
			"/cms": { section?: string };
			"/cms/catalog": Record<string, never>;
			"/cms/contentiq": Record<string, never>;
			"/cms/contentiq/asset-browser": Record<string, never>;
			"/cms/deployments": Record<string, never>;
			"/cms/login": Record<string, never>;
			"/cms/projects": Record<string, never>;
			"/cms/store-frontiq": Record<string, never>;
			"/cms/store-frontiq/blueprint-studio": Record<string, never>;
			"/cms/store-frontiq/composeriq": Record<string, never>;
			"/cms/store-frontiq/layout-studio": Record<string, never>;
			"/cms/store-frontiq/layout-studio/fragment-designer": Record<string, never>;
			"/cms/store-frontiq/page-editor": Record<string, never>;
			"/cms/[...section]": { section: string };
			"/dashboard": Record<string, never>;
			"/dashboard/ask-gene": Record<string, never>;
			"/dashboard/conventional": Record<string, never>
		};
		Pathname(): "/" | "/arena" | "/arena/" | "/cms" | "/cms/" | "/cms/catalog" | "/cms/catalog/" | "/cms/contentiq" | "/cms/contentiq/" | "/cms/contentiq/asset-browser" | "/cms/contentiq/asset-browser/" | "/cms/deployments" | "/cms/deployments/" | "/cms/login" | "/cms/login/" | "/cms/projects" | "/cms/projects/" | "/cms/store-frontiq" | "/cms/store-frontiq/" | "/cms/store-frontiq/blueprint-studio" | "/cms/store-frontiq/blueprint-studio/" | "/cms/store-frontiq/composeriq" | "/cms/store-frontiq/composeriq/" | "/cms/store-frontiq/layout-studio" | "/cms/store-frontiq/layout-studio/" | "/cms/store-frontiq/layout-studio/fragment-designer" | "/cms/store-frontiq/layout-studio/fragment-designer/" | "/cms/store-frontiq/page-editor" | "/cms/store-frontiq/page-editor/" | `/cms/${string}` & {} | `/cms/${string}/` & {} | "/dashboard" | "/dashboard/" | "/dashboard/ask-gene" | "/dashboard/ask-gene/" | "/dashboard/conventional" | "/dashboard/conventional/";
		ResolvedPathname(): `${"" | `/${string}`}${ReturnType<AppTypes['Pathname']>}`;
		Asset(): "/images/rbm-logo.svg" | string & {};
	}
}
# dotComIQ Studio — UI Theme & Structure (for RH TAT App)

This document is a **full outline** of the UI theme, styling, layout structure, and flows used in dotComIQ Studio so you can replicate the same look and behavior in the **RH TAT** app.

---

## 1. Design Tokens (Theme & Styling)

### 1.1 Color Palette

| Role | Hex | Usage |
|------|-----|--------|
| **Primary (brand red)** | `#b71c1c` / `#d32f2f` / `#FF0000` | Logo, primary buttons, selected tab, active nav, links |
| **Primary hover** | `#b71c1c` darker / `red-700` | Button hover |
| **Secondary** | `#424242` / `#616161` | Secondary text, secondary buttons |
| **Background default** | `#f5f5f5` / `#f3f4f6` (gray-50) | Page background |
| **Background white** | `#ffffff` | Cards, header, sidebar, main content |
| **Footer** | `#111111` | Footer background |
| **Text primary** | `#000` / `gray-800` | Headings, primary text |
| **Text secondary** | `gray-600` / `gray-700` | Descriptions, captions |
| **Text muted** | `gray-500` | Placeholders, hints |
| **Border** | `#eee` / `gray-200` / `gray-300` | Dividers, card borders |
| **Success** | `green-100` bg, `green-800` text | Status “published”, success states |
| **Draft** | `gray-100` bg, `gray-700` text | Status “draft” |
| **Warning/Review** | `amber-100` bg, `amber-700` text | Status “in_review”, warnings |
| **Error** | `red-50` bg, `red-700` text | Error messages, delete actions |
| **Link / action** | `blue-600`, hover underline | Breadcrumbs, inline links |

### 1.2 Typography

| Element | Font | Size / Weight | Notes |
|---------|------|----------------|-------|
| **App / body** | Inter, system-ui, sans-serif | 1rem, normal | Primary UI font (Svelte); Next uses Inter from `next/font` |
| **Alternate (Next)** | Santhoshi | — | Used in theme.ts / MainLayout for a different look |
| **Headings** | Same as body | font-semibold / font-bold | h1: 2xl (1.5rem), h2: lg (1.125rem) |
| **Monospace / typewriter** | monospace | 2rem–2.5rem, bold | Header tagline line |
| **Small / caption** | Same | 0.75rem–0.9rem | Footer, status badges |

**Font loading (Next.js):**
```ts
// app/layout.tsx
import { Inter } from 'next/font/google'
const inter = Inter({ subsets: ['latin'] })
// <body className={inter.className}>
```

**Font (Svelte/Tailwind):**
```js
// tailwind.config.js
theme: {
  extend: {
    fontFamily: {
      sans: ['Inter', 'system-ui', 'sans-serif'],
    },
  },
}
```

### 1.3 Spacing & Sizing

- **Container padding**: `px-4` / `py-8` (main content), `p-6` (CMS main), `p-2` / `p-4` (sidebar)
- **Section gaps**: `gap-2`, `gap-4`, `mb-4`, `mt-8`
- **Sidebar width**: `260px` (Next MUI drawer) / `w-64` (16rem, Svelte)
- **Header height**: ~113px total (AppBar + typewriter line) for sidebar top offset
- **Footer**: `pt-6 pb-2`–`pb-4`, `mt-12`–`marginTop: 50px`
- **Border radius**: `rounded` (0.25rem), `rounded-lg` (0.5rem) for cards/modals

### 1.4 Shadows & Borders

- **Header**: `boxShadow: '0 2px 4px rgba(0,0,0,0.1)'` / `shadow-sm`
- **Cards / sidebar (CMS)**: `border border-gray-300`, `shadow` (Svelte)
- **Modals**: `shadow-xl`, `rounded-lg`
- **Dividers**: `border-b border-gray-200` / `divide-y divide-gray-200`

---

## 2. Tailwind Configuration (Svelte / Standalone)

Use this as the base Tailwind config to mirror dotComIQ Studio:

```js
// tailwind.config.js
export default {
  content: ['./src/**/*.{html,js,svelte,ts}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      colors: {
        primary: {
          DEFAULT: '#b71c1c',
          hover: '#8b0000',
        },
        footer: '#111111',
      },
    },
  },
  plugins: [],
};
```

No extra plugins required; use Tailwind utility classes for layout and colors.

---

## 3. Global CSS

### 3.1 Base (body)

```css
body {
  font-family: 'Inter', sans-serif;
  background-color: #f3f4f6;  /* gray-50 */
  margin: 0;
  padding: 0;
}
```

### 3.2 Cursor-blink (typewriter)

```css
@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

.cursor-blink::after {
  content: '';
  display: inline-block;
  width: 8px;
  height: 1em;
  background: black;
  margin-left: 2px;
  animation: blink 1s steps(2, start) infinite;
  vertical-align: text-bottom;
}
```

---

## 4. MUI Theme (Next.js / React)

If RH TAT uses Material-UI, use this theme:

```ts
// theme.ts or mui-theme.ts
import { createTheme } from '@mui/material/styles';

const theme = createTheme({
  palette: {
    primary: { main: '#b71c1c' },   // or #d32f2f
    secondary: { main: '#424242' },
    background: { default: '#f5f5f5' },
  },
  typography: {
    fontFamily: 'Inter, sans-serif',
  },
});
```

**Tabs (dashboard) styling:**
- AppBar: white bg, border bottom `1px solid #eee`
- Tab selected: text red, bg `#f0f0f0`, borderRadius `16px`
- Tab indicator: red, height 3px
- Tab hover: bg `#eee`

**Sidebar (MUI Drawer):**
- Paper: white, border right `1px solid #eee`, top offset `113px`
- Selected item: color red, font bold
- Default item: color `#333`

**Footer (MUI):**
- bg `#111`, text white, font Santoshi (or Inter)

---

## 5. Layout Structure

### 5.1 High-Level Shell

```
┌─────────────────────────────────────────────────────────────────┐
│  HEADER (white, shadow)                                          │
│  • Logo/title left  • Nav links right (Dashboard, CMS, Arena)     │
├─────────────────────────────────────────────────────────────────┤
│  TYPEWRITER LINE (optional) — monospace, centered, cursor-blink  │
├──────────────┬──────────────────────────────────────────────────┤
│  SIDEBAR     │  MAIN CONTENT                                     │
│  (260px)     │  • Breadcrumbs (CMS) or page title                │
│  • Sections  │  • Actions bar (Back, Add, etc.)                  │
│  • Items     │  • Content (list, form, or placeholder)            │
│  • Selected  │  • (Dashboard: optional tabs above content)       │
│  = red       │                                                   │
│              │                                                   │
├──────────────┴──────────────────────────────────────────────────┤
│  FOOTER (black #111, white text, links, copyright)                │
└─────────────────────────────────────────────────────────────────┘
```

### 5.2 Public / Dashboard Layout (Svelte)

- **Wrapper**: `min-h-screen flex flex-col bg-gray-50`
- **Header**: `bg-white shadow-sm`, flex with logo + nav
- **Typewriter**: `w-full bg-white py-2 text-center font-mono text-2xl font-bold text-black min-h-[30px]` + cursor-blink
- **Content**: `flex-1 container mx-auto px-4 py-8`
- **Footer**: `bg-[#111] text-white`, 3 columns (About, For You, Follow), then copyright bar

### 5.3 CMS Layout (CmsStudioLayout)

- **Wrapper**: `flex min-h-screen flex-col`
- **Header**: `h-20`, `border-b border-gray-200`, `bg-gradient-to-r from-white to-gray-200`, logo + tagline left, user + Logout right
- **Body**: `flex flex-1 overflow-hidden`, `min-height: calc(100vh - 120px)`
  - **Sidebar**: `w-64 shrink-0`, `rounded-lg border border-gray-300 bg-gray-100 p-2 shadow`, collapsible sections (`<details>`), list of links
  - **Main**: `flex-1 overflow-y-auto bg-white p-6`
- **Footer**: `h-10 border-t border-gray-300 bg-gray-200 text-xs text-gray-600` centered

---

## 6. Component Patterns

### 6.1 Buttons

| Type | Classes / style |
|------|------------------|
| **Primary** | `rounded bg-blue-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-700` (or red: `bg-red-600 hover:bg-red-700`) |
| **Secondary** | `rounded border border-gray-400 px-3 py-1.5 text-sm hover:bg-gray-100` |
| **Danger** | `rounded px-2 py-1 text-xs text-red-600 hover:bg-red-50` |
| **Small action** | `rounded px-2 py-1 text-xs hover:bg-gray-100` or `hover:bg-gray-200` |
| **Status** (Publish) | `rounded px-2 py-1 text-xs bg-green-100` (Unpublish: `bg-gray-200`, Rollback: `bg-amber-100`, Schedule: `bg-gray-200`) |
| **Logout** | `rounded border border-red-400 px-3 py-1.5 text-xs font-medium uppercase text-red-600 hover:border-red-600 hover:bg-red-50` |

### 6.2 Cards / Lists

- **Card container**: `rounded border border-gray-300 bg-white`
- **List**: `divide-y divide-gray-200`
- **List item**: `flex flex-wrap items-center justify-between gap-2 px-4 py-3`, hover `hover:bg-gray-50`
- **Status badge**: `rounded px-2 py-0.5 text-xs` + `bg-green-100 text-green-800` (published) or `bg-gray-100 text-gray-700` (draft) or `bg-amber-100 text-amber-800` (in_review)

### 6.3 Forms & Inputs

- **Input**: `rounded border border-gray-300 px-3 py-2 text-sm` (or `py-1.5` for compact)
- **Select**: same border/radius, `w-full`
- **Error message**: `rounded border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700`

### 6.4 Modals / Dialogs

- **Overlay**: `fixed inset-0 z-50 flex items-center justify-center bg-black/50`
- **Panel**: `bg-white rounded-lg shadow-xl max-w-md w-full mx-4 p-6`
- **Primary action**: `w-full py-3 px-4 bg-red-600 text-white rounded hover:bg-red-700 font-medium`
- **Secondary action**: `w-full py-3 px-4 border-2 border-red-600 text-red-600 rounded hover:bg-red-50 font-medium`

### 6.5 Breadcrumbs

- **Container**: `flex flex-wrap items-center gap-2 text-sm`
- **Link**: `text-blue-600 hover:underline`
- **Separator**: `text-gray-400` `/`
- **Current**: `font-medium text-gray-800` (no link)

### 6.6 Headings

- **Page title**: `text-2xl font-semibold text-gray-800 mb-2`
- **Section**: `text-lg font-semibold text-gray-800 mb-2 mt-8`
- **Subtext**: `text-gray-600` or `text-gray-700`, `text-sm` where appropriate

---

## 7. Navigation & Flows

### 7.1 Route Map (Svelte)

| Path | Layout | Content |
|------|--------|---------|
| `/` | Header + Footer | Redirect to `/dashboard` |
| `/dashboard` | Header + Footer + AIJourneyModal | Choose Conventional vs Ask Gene → `/dashboard/conventional` or `/dashboard/ask-gene` |
| `/dashboard/conventional` | Same | Conventional dashboard content |
| `/dashboard/ask-gene` | Same | Ask Gene (AI) content |
| `/arena` | Same | Arena page |
| `/cms` | CmsStudioLayout | CMS home / welcome |
| `/cms/login` | (standalone or minimal) | Login form |
| `/cms/catalog` | CmsStudioLayout | Catalog Manager (drill-down) |
| `/cms/projects` | CmsStudioLayout | Projects (list, detail, tabs) |
| `/cms/layout` | CmsStudioLayout | Stores & Layouts |
| `/cms/contentiq/asset-browser` | CmsStudioLayout | Asset browser |
| `/cms/store-frontiq/*` | CmsStudioLayout | Store-Front Configurator sub-routes |
| `/cms/deployments` | CmsStudioLayout | Deployments |
| `/cms/[...section]` | CmsStudioLayout | Placeholder for other CMS sections |

### 7.2 Next.js Route Map

| Path | Layout | Content |
|------|--------|---------|
| `/` | Root | SetupWizard |
| `/login` | Root | Login |
| `/dashboard` | MainLayout (Header + Tabs + Sidebar + Footer) | Dashboard + AIJourneyModal |
| `/cms` | CMSLayout (CMSAuthGuard + Box) | Catalog Manager (main CMS page) |
| `/cms/layout` | CMSLayout | Stores & Layouts |
| `/cms/projects` | CMSLayout | Projects |
| `/setup` | Root | Setup wizard |

### 7.3 User Flows

1. **Entry**: Land on `/` → redirect to `/dashboard` (Svelte) or show SetupWizard (Next).
2. **Dashboard**: Modal “Choose Your Journey” → Conventional or Ask Gene; store in localStorage, go to corresponding dashboard route.
3. **CMS**: From nav “CMS” → `/cms` → CmsStudioLayout with sidebar (ContentIQ, Project Center, ExperienceIQ, etc.) → click section (e.g. Catalog, Projects, Stores & Layouts) → drill-down or list/detail.
4. **Catalog**: Catalogs list → Categories → Products → SKUs; breadcrumb back; actions per row (Edit, Delete, Publish, Unpublish, Schedule, Add to project, etc.).
5. **Projects**: List projects → select one → tabs (Assets, Locks, Members, Logs); Create, Export, Import, Submit for approval, Approve, Publish.
6. **Logout (CMS)**: Button in CmsHeader → clearAuthUser(), goto `/cms/login`.

---

## 8. File Structure (Reference)

```
frontend-svelte/
├── src/
│   ├── app.css              # Tailwind + cursor-blink
│   ├── app.html             # <title>, no font link (add Inter if needed)
│   ├── lib/
│   │   ├── Header.svelte    # Logo, nav, typewriter
│   │   ├── Footer.svelte    # Dark footer, 3 columns + copyright
│   │   ├── Sidebar.svelte   # Category + items, selected = red
│   │   ├── navSections.js   # Dashboard sidebar sections
│   │   ├── AIJourneyModal.svelte
│   │   └── cms/
│   │       ├── CmsStudioLayout.svelte  # CMS shell
│   │       ├── CmsHeader.svelte
│   │       ├── CmsFooter.svelte
│   │       └── cmsApi.js
│   └── routes/
│       ├── +layout.svelte   # Just app.css
│       ├── +page.svelte     # Redirect to /dashboard
│       ├── dashboard/+page.svelte
│       ├── cms/+layout.svelte
│       ├── cms/+page.svelte
│       ├── cms/catalog/+page.svelte
│       ├── cms/projects/+page.svelte
│       └── ...
├── tailwind.config.js
└── package.json

frontend/ (Next.js)
├── app/
│   ├── layout.tsx           # Inter font, MUIProvider
│   ├── theme.ts             # MUI theme (optional)
│   ├── page.tsx
│   ├── dashboard/page.tsx
│   └── cms/layout.tsx
├── components/
│   ├── MUIProvider.tsx       # ThemeProvider + CssBaseline
│   ├── MainLayout.tsx       # AppBar, Tabs, Sidebar, main, Footer
│   ├── Header.tsx
│   ├── Sidebar.tsx          # navSections, Drawer
│   ├── Footer.tsx
│   └── AIJourneyModal.tsx
├── lib/mui-theme.ts
└── styles/globals.css
```

---

## 9. Checklist for RH TAT App

To reuse this UI in RH TAT:

1. **Theme**: Add the same color palette (primary red, gray backgrounds, footer #111) and Inter (or chosen font) to your Tailwind/MUI config.
2. **Global CSS**: Use the same body background and cursor-blink keyframes if you use a typewriter line.
3. **Layout**: Implement the same shell — header (optional typewriter), sidebar (260px / w-64), main content, footer.
4. **Components**: Reuse button classes (primary blue/red, secondary border, danger, status badges), card/list styles, form and error styles, modal overlay + panel.
5. **Navigation**: Define equivalent routes and flows (e.g. dashboard with optional journey modal, CMS-like section sidebar + main).
6. **CMS-specific**: If RH TAT has a “studio” area, use CmsStudioLayout-style header (gradient, user + logout) and collapsible sidebar with module groups.

This gives you a **full outline** of the dotComIQ Studio UI theme, structure, and flows to replicate in the RH TAT app.

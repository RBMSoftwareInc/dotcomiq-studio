/**
 * CMS API client — matches backend /api/v1/cms (catalog, auth, projects, scheduled, assets).
 * Auth: getAuthUser, setAuthUser, clearAuthUser; requests send X-User-Id / X-User-Role when logged in.
 */
export const API_BASE =
  typeof import.meta.env !== 'undefined' && import.meta.env?.VITE_API_BASE
    ? import.meta.env.VITE_API_BASE
    : '';

const CMS_BASE = `${API_BASE}/api/v1/cms`;
const CMS_USER_KEY = 'cms_user';

export function getAuthUser() {
  if (typeof window === 'undefined') return null;
  try {
    const raw = localStorage.getItem(CMS_USER_KEY);
    if (!raw) return null;
    const u = JSON.parse(raw);
    return u && typeof u.id === 'number' && u.role ? u : null;
  } catch {
    return null;
  }
}

export function setAuthUser(user) {
  if (typeof window !== 'undefined') localStorage.setItem(CMS_USER_KEY, JSON.stringify(user));
}

export function clearAuthUser() {
  if (typeof window !== 'undefined') localStorage.removeItem(CMS_USER_KEY);
}

function authHeaders() {
  const u = getAuthUser();
  if (!u) return {};
  return { 'X-User-Id': String(u.id), 'X-User-Role': u.role };
}

async function cmsRequest(path, options = {}) {
  const url = path.startsWith('http') ? path : `${CMS_BASE}${path}`;
  const res = await fetch(url, {
    ...options,
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...authHeaders(),
      ...options.headers,
    },
  });
  const text = await res.text();
  if (!res.ok) {
    const err = new Error(text || res.statusText);
    err.status = res.status;
    err.body = text;
    throw err;
  }
  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

/** Low-level: path relative to /api/v1/cms */
export function cmsApi(path, options = {}) {
  return cmsRequest(path, { ...options, headers: { ...authHeaders(), ...options.headers } });
}

export function cmsPost(path, body) {
  return cmsRequest(path, { method: 'POST', body: body != null ? JSON.stringify(body) : undefined });
}

export function cmsPut(path, body) {
  return cmsRequest(path, { method: 'PUT', body: body != null ? JSON.stringify(body) : undefined });
}

export function cmsPatch(path, body) {
  return cmsRequest(path, { method: 'PATCH', body: body != null ? JSON.stringify(body) : undefined });
}

export function cmsDelete(path) {
  return cmsRequest(path, { method: 'DELETE' });
}

// ---------- Auth ----------
export const authApi = {
  users: () => cmsApi('/auth/users'),
  login: (email, password) => cmsPost('/auth/login', { email, password }),
};

// ---------- Catalog ----------
export const catalogApi = {
  catalogs: () => cmsApi('/catalogs'),
  catalog: (id) => cmsApi(`/catalogs/${id}`),
  createCatalog: (body) => cmsPost('/catalogs', body),
  updateCatalog: (id, body) => cmsPut(`/catalogs/${id}`, body),
  deleteCatalog: (id) => cmsDelete(`/catalogs/${id}`),
  publishCatalog: (id) => cmsPost(`/catalogs/${id}/publish`),
  unpublishCatalog: (id) => cmsPost(`/catalogs/${id}/unpublish`),
  rollbackCatalog: (id) => cmsPost(`/catalogs/${id}/rollback`),
  schedulePublishCatalog: (id, scheduled_at) => cmsPost(`/catalogs/${id}/schedule-publish`, { scheduled_at }),

  categories: (catalogId) => cmsApi(`/catalogs/${catalogId}/categories`),
  category: (id) => cmsApi(`/categories/${id}`),
  createCategory: (catalogId, body) => cmsPost(`/catalogs/${catalogId}/categories`, body),
  updateCategory: (id, body) => cmsPut(`/categories/${id}`, body),
  deleteCategory: (id) => cmsDelete(`/categories/${id}`),
  publishCategory: (id) => cmsPost(`/categories/${id}/publish`),
  unpublishCategory: (id) => cmsPost(`/categories/${id}/unpublish`),
  rollbackCategory: (id) => cmsPost(`/categories/${id}/rollback`),
  schedulePublishCategory: (id, scheduled_at) => cmsPost(`/categories/${id}/schedule-publish`, { scheduled_at }),

  products: (categoryId) => cmsApi(`/categories/${categoryId}/products`),
  product: (id) => cmsApi(`/products/${id}`),
  createProduct: (categoryId, body) => cmsPost(`/categories/${categoryId}/products`, body),
  updateProduct: (id, body) => cmsPut(`/products/${id}`, body),
  deleteProduct: (id) => cmsDelete(`/products/${id}`),
  publishProduct: (id) => cmsPost(`/products/${id}/publish`),
  unpublishProduct: (id) => cmsPost(`/products/${id}/unpublish`),
  rollbackProduct: (id) => cmsPost(`/products/${id}/rollback`),
  schedulePublishProduct: (id, scheduled_at) => cmsPost(`/products/${id}/schedule-publish`, { scheduled_at }),

  skus: (productId) => cmsApi(`/products/${productId}/skus`),
  sku: (id) => cmsApi(`/skus/${id}`),
  createSku: (productId, body) => cmsPost(`/products/${productId}/skus`, body),
  updateSku: (id, body) => cmsPut(`/skus/${id}`, body),
  deleteSku: (id) => cmsDelete(`/skus/${id}`),

  getProductImages: (productId, skuId) =>
    skuId != null ? cmsApi(`/products/${productId}/images?sku_id=${skuId}`) : cmsApi(`/products/${productId}/images`),
  addProductImage: (productId, body) => cmsPost(`/products/${productId}/images`, body),
};

// ---------- Scheduled publish ----------
export const scheduledApi = {
  list: () => cmsApi('/scheduled'),
  apply: () => cmsPost('/scheduled/apply'),
};

// ---------- Layout (stores & layouts; prefix /api/v1/cms/layout) ----------
const LAYOUT_BASE = `${API_BASE}/api/v1/cms/layout`;

async function layoutRequest(path, options = {}) {
  const url = path.startsWith('http') ? path : `${LAYOUT_BASE}${path}`;
  const res = await fetch(url, {
    ...options,
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...authHeaders(),
      ...options.headers,
    },
  });
  const text = await res.text();
  if (!res.ok) {
    const err = new Error(text || res.statusText);
    err.status = res.status;
    err.body = text;
    throw err;
  }
  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

export const layoutApi = {
  stores: () => layoutRequest('/stores/list'),
  layoutsByStore: (storeId) => layoutRequest(`/layouts/store/${storeId}`),
};

// ---------- Projects (prefix /api/v1/cms/projects) ----------
const PROJECTS_BASE = `${API_BASE}/api/v1/cms/projects`;

async function projectRequest(path, options = {}) {
  const url = path.startsWith('http') ? path : `${PROJECTS_BASE}${path}`;
  const res = await fetch(url, {
    ...options,
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...authHeaders(),
      ...options.headers,
    },
  });
  const text = await res.text();
  if (!res.ok) {
    const err = new Error(text || res.statusText);
    err.status = res.status;
    err.body = text;
    throw err;
  }
  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

export const projectApi = {
  list: () => projectRequest('/fetchAll'),
  get: (id) => projectRequest(`/fetch/${id}`),
  create: (body) => projectRequest('/create', { method: 'POST', body: JSON.stringify(body) }),
  update: (id, body) => projectRequest(`/update/${id}`, { method: 'PATCH', body: JSON.stringify(body) }),
  delete: (id) => projectRequest(`/delete/${id}`, { method: 'DELETE' }),
  getAssets: (projectId) => projectRequest(`/fetch/${projectId}/assets`),
  addAsset: (projectId, body) => projectRequest(`/fetch/${projectId}/assets`, { method: 'POST', body: JSON.stringify(body) }),
  removeAsset: (projectId, assetId) => projectRequest(`/fetch/${projectId}/assets/${assetId}`, { method: 'DELETE' }),
  getLocks: (projectId) => projectRequest(`/fetch/${projectId}/locks`),
  lock: (body) => projectRequest('/lock', { method: 'POST', body: JSON.stringify(body) }),
  unlock: (body) => projectRequest('/unlock', { method: 'POST', body: JSON.stringify(body) }),
  submitForApproval: (projectId) => projectRequest(`/fetch/${projectId}/submit`, { method: 'POST' }),
  approve: (projectId) => projectRequest(`/fetch/${projectId}/approve`, { method: 'POST' }),
  publishProject: (projectId) => projectRequest(`/fetch/${projectId}/publish`, { method: 'POST' }),
  getMembers: (projectId) => projectRequest(`/fetch/${projectId}/members`),
  addMember: (projectId, body) => projectRequest(`/fetch/${projectId}/members`, { method: 'POST', body: JSON.stringify(body) }),
  removeMember: (projectId, memberId) => projectRequest(`/fetch/${projectId}/members/${memberId}`, { method: 'DELETE' }),
  getLogs: (projectId) => projectRequest(`/fetch/${projectId}/logs`),
  addLog: (projectId, body) => projectRequest(`/update/${projectId}/logs`, { method: 'POST', body: JSON.stringify(body) }),
  exportProject: (projectId) => projectRequest(`/fetch/${projectId}/export`),
  importProject: (payload) => projectRequest('/import', { method: 'POST', body: JSON.stringify(payload) }),
};

// ---------- Asset upload (multipart) ----------
export async function uploadAsset(file) {
  const url = `${CMS_BASE}/assets/upload`;
  const form = new FormData();
  form.append('file', file);
  const res = await fetch(url, {
    method: 'POST',
    body: form,
    headers: authHeaders(),
  });
  const text = await res.text();
  if (!res.ok) {
    const err = new Error(text || res.statusText);
    err.status = res.status;
    err.body = text;
    throw err;
  }
  return JSON.parse(text || '{}');
}

// Backward compatibility: CMS_API_BASE for code that builds paths manually
export const CMS_API_BASE = CMS_BASE;

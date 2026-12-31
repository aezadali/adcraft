// Centralized API client for AdCraft AI

export interface ScrapedProductData {
  product_url: string
  product_name: string
  brand: string
  price: string
  product_description: string
  product_features: string[]
  product_images: string[]
  target_audience?: string
  scrape_status: string
  message?: string
}

export interface AdCopyVariationData {
  id: number
  angle: string
  headline: string
  body: string
  cta: string
  supporting_text?: string
}

export interface BannerResponseData {
  success: boolean
  banner_id: string
  image_url: string
  image_base64?: string
  template_id: string
  dimensions: {
    width: number
    height: number
    aspect_ratio: string
  }
  metadata: {
    banner_id: string
    template_id: string
    format: string
    width: number
    height: number
    aspect_ratio: string
    file_format: string
    file_size_bytes: number
    created_at: string
    engine_used?: string
    model_used?: string | null
  }
  generation_status: string
  engine_used?: string
  model_used?: string | null
  message?: string
}

export interface ProjectData {
  id: string
  name: string
  product_url: string
  product_name: string
  brand: string
  price: string
  product_description: string
  product_features: string[]
  product_images: string[]
  selected_image: string
  target_audience: string
  brand_tone: string
  generated_copies: AdCopyVariationData[]
  selected_copy_index: number
  selected_template_id: string
  selected_format: string
  banner_id: string
  banner_url: string
  banner_base64: string
  status: string
  downloads_count: number
  created_at: string
  updated_at: string
}

export interface TemplateData {
  id: string
  name: string
  description: string
  category: string
  preview_placeholder_color: string
  preview_image: string
  platforms: string[]
  ratios: string[]
  supported_formats: string[]
}

export interface BrandKitData {
  id: string
  brand_name: string
  website: string
  logo_url: string
  colors: string[]
  headline_font: string
  body_font: string
  default_cta: string
  updated_at: string
}

export interface SettingsData {
  id: string
  first_name: string
  last_name: string
  email: string
  role: string
  avatar_url: string
  default_tone: string
  default_language: string
  default_format: string
  default_template: string
  notify_product_updates: boolean
  notify_generation_complete: boolean
  updated_at: string
}

export interface NotificationData {
  id: string
  type: string
  title: string
  message: string
  read: boolean
  link?: string
  created_at: string
}

export interface DashboardStatsData {
  total_projects: number
  ads_generated: number
  total_downloads: number
  monthly_usage_current: number
  monthly_usage_limit: number
  recent_projects: ProjectData[]
}

export interface AuthUserData {
  id: string
  full_name: string
  email: string
  role: string
  avatar_url: string
  created_at: string
}

export interface AuthResponseData {
  success: boolean
  token: string
  user: AuthUserData
  message?: string
}

export interface AdminUserItem {
  id: string
  full_name: string
  email: string
  role: string
  created_at: string
  project_count: number
}

export interface TelemetryPoint {
  label: string
  count: number
}

export interface AdminOverviewData {
  total_users: number
  total_projects: number
  total_ads_generated: number
  total_downloads: number
  active_sessions: number
  template_distribution: TelemetryPoint[]
  status_breakdown: TelemetryPoint[]
  format_distribution: TelemetryPoint[]
  users: AdminUserItem[]
  recent_events: { id: string; type: string; title: string; message: string; created_at: string }[]
}

export interface BillingPaymentItem {
  id: string
  stripe_session_id: string
  amount_cents: number
  currency: string
  plan: string
  status: string
  description: string
  created_at: string
}

export interface BillingStatusData {
  plan: 'free' | 'premium'
  status: string
  current_period_end: string
  monthly_usage_current: number
  monthly_usage_limit: number | null
  stripe_configured: boolean
  payments: BillingPaymentItem[]
}

export interface CheckoutSessionResponse {
  mode: 'stripe' | 'unconfigured'
  checkout_url: string | null
  session_id: string | null
  message: string
}

const API_BASE = (process.env.NEXT_PUBLIC_API_URL || '/api').replace(/\/+$/, '')

export const AUTH_TOKEN_KEY = 'adcraft_auth_token'
export const AUTH_USER_KEY = 'adcraft_auth_user'

function getAuthHeaders(extra?: Record<string, string>): Record<string, string> {
  const headers: Record<string, string> = { ...(extra || {}) }
  if (typeof window !== 'undefined') {
    const token = window.localStorage.getItem(AUTH_TOKEN_KEY)
    if (token) {
      headers['Authorization'] = `Bearer ${token}`
    }
  }
  return headers
}

// Fallback data when backend is starting or offline
const fallbackProduct: ScrapedProductData = {
  product_url: 'https://auralabs.com/products/aura-pro',
  product_name: 'Aura Pro Wireless Headphones',
  brand: 'Aura Labs',
  price: 'Rs. 8,999',
  product_description: 'Premium wireless headphones engineered for all-day focus, with adaptive noise cancellation and immersive spatial audio.',
  product_features: [
    '40-hour battery with quick charge',
    'Adaptive noise cancellation',
    'Cloud-soft memory foam cushions'
  ],
  product_images: [
    'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixlib=rb-4.1.0&q=85&w=1200',
    'https://images.unsplash.com/photo-1618366712010-f4ae9c647dcb?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixlib=rb-4.1.0&q=85&w=900'
  ],
  scrape_status: 'success'
}

// ==================== 1. Scrape & Copy Generation ====================

export async function scrapeProductUrl(productUrl: string): Promise<ScrapedProductData> {
  try {
    const res = await fetch(`${API_BASE}/products/scrape`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ product_url: productUrl })
    })
    if (res.ok) {
      return await res.json()
    }
    const err = await res.json().catch(() => ({}))
    throw new Error(err?.error?.message || `Failed with status ${res.status}`)
  } catch (err: any) {
    if (err?.message && !err.message.includes('fetch')) {
      throw err
    }
    console.warn('[AdCraft API] Backend unavailable, using intelligent fallback:', err)
    return { ...fallbackProduct, product_url: productUrl }
  }
}

export async function generateAdCopies(payload: {
  product_name: string
  product_description: string
  product_features: string[]
  brand?: string
  price?: string
  target_audience?: string
  brand_tone?: string
  language?: string
  creativity?: number
  call_to_action?: string
}): Promise<AdCopyVariationData[]> {
  try {
    const res = await fetch(`${API_BASE}/copy/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
    if (res.ok) {
      const data = await res.json()
      if (data.variations && data.variations.length > 0) {
        return data.variations
      }
    }
  } catch (err) {
    console.warn('[AdCraft API] Copy generation fallback:', err)
  }

  // Built-in framework fallback
  const p = payload.product_name || 'Aura Pro'
  return [
    { id: 1, angle: 'Problem–Solution', headline: `Your focus deserves better.`, body: `Block the noise. Find your flow. ${p} adapts to your world with intelligent noise cancellation.`, cta: payload.call_to_action || 'Shop Now', supporting_text: 'Work without distractions — wherever work takes you.' },
    { id: 2, angle: 'FOMO', headline: `The headphones everyone’s talking about.`, body: `Your playlist has been waiting. Join thousands upgrading to 40-hour sound and cloud-soft comfort.`, cta: payload.call_to_action || 'Shop Now', supporting_text: 'Don’t miss the sound upgrade of the year.' },
    { id: 3, angle: 'Testimonial', headline: `“I forgot I was wearing them.”`, body: `That’s what creators say after a full workday in ${p}. Premium comfort meets powerful adaptive sound.`, cta: payload.call_to_action || 'Shop Now', supporting_text: 'Designed for deep work. Loved all day.' },
    { id: 4, angle: 'Benefits-focused', headline: `More focus. More music. Less charging.`, body: `Get 40 hours of immersive audio, all-day comfort, and adaptive noise control in one design.`, cta: payload.call_to_action || 'Shop Now', supporting_text: 'Everything you need to stay in your zone.' },
    { id: 5, angle: 'Emotional appeal', headline: `Make space for what moves you.`, body: `Some moments deserve your full attention. ${p} brings every note closer and lets the world fade away.`, cta: payload.call_to_action || 'Shop Now', supporting_text: 'Hear more. Feel more.' },
    { id: 6, angle: 'Social proof', headline: `The new standard for focused work.`, body: `Trusted by 12,000+ creators and professionals who want exceptional sound without distractions.`, cta: payload.call_to_action || 'Shop Now', supporting_text: 'Rated 4.9 by people who live in their headphones.' },
    { id: 7, angle: 'Promotional offer', headline: `Premium sound. Launch-week price.`, body: `Meet ${p} and save 15% this week only. Immersive sound, 40-hour battery, and shipping on us.`, cta: payload.call_to_action || 'Shop Now', supporting_text: 'Your best listening experience starts now.' },
    { id: 8, angle: 'Curiosity', headline: `What does focus sound like?`, body: `It sounds like your favorite track with nothing in the way. Discover adaptive quiet designed around you.`, cta: payload.call_to_action || 'Shop Now', supporting_text: 'Put them on. Tune everything else out.' },
    { id: 9, angle: 'Feature-focused', headline: `40 hours. Zero distractions.`, body: `Adaptive noise cancellation responds in real time while spatial drivers reveal details you’ve never heard.`, cta: payload.call_to_action || 'Shop Now', supporting_text: 'Serious technology. Effortless listening.' },
    { id: 10, angle: 'Direct response', headline: `Upgrade your everyday audio.`, body: `Stop settling for short battery life. Switch to ${p} today and hear the difference.`, cta: payload.call_to_action || 'Shop Now', supporting_text: 'Order now with free 2-day shipping.' }
  ]
}

// ==================== 2. Banner Generation ====================

export async function generateBanner(payload: {
  product_name: string
  product_description?: string
  product_image?: string
  headline: string
  body?: string
  cta?: string
  price?: string
  brand?: string
  template_id: string
  format?: string
  logo_url?: string
  headline_font?: string
  body_font?: string
  custom_colors?: string[]
  hidden_layers?: string[]
}): Promise<BannerResponseData> {
  const res = await fetch(`${API_BASE}/banners/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })
  if (!res.ok) {
    const errorJson = await res.json().catch(() => ({}))
    throw new Error(errorJson?.error?.message || `Generation failed with status ${res.status}`)
  }
  return await res.json()
}

// ==================== 3. Templates & Formats ====================

export async function getTemplates(params?: {
  category?: string
  platform?: string
  ratio?: string
  q?: string
}): Promise<TemplateData[]> {
  try {
    const query = new URLSearchParams()
    if (params?.category) query.append('category', params.category)
    if (params?.platform) query.append('platform', params.platform)
    if (params?.ratio) query.append('ratio', params.ratio)
    if (params?.q) query.append('q', params.q)

    const url = `${API_BASE}/banners/templates${query.toString() ? `?${query.toString()}` : ''}`
    const res = await fetch(url)
    if (res.ok) {
      return await res.json()
    }
  } catch (err) {
    console.warn('[AdCraft API] Templates fetch fallback:', err)
  }

  // Fallback template catalog
  return [
    {
      id: 'product_focus',
      name: 'Product Focus',
      description: 'Hero product showcase with bold headline and high-conversion CTA',
      category: 'Electronics',
      preview_placeholder_color: '#0B1224',
      preview_image: '/templates/product_focus.png',
      platforms: ['Instagram', 'Facebook', 'TikTok', 'Twitter/X'],
      ratios: ['1:1 Square', '9:16 Story', '4:5 Portrait'],
      supported_formats: ['1080x1080', '1080x1920', '1080x1350', '1200x630']
    },
    {
      id: 'promotional',
      name: 'Promotional Offer',
      description: 'High-energy diagonal poster with ticker ribbon and starburst price seal',
      category: 'E-commerce',
      preview_placeholder_color: '#FF4D4D',
      preview_image: '/templates/promotional.png',
      platforms: ['Instagram', 'Facebook', 'TikTok'],
      ratios: ['1:1 Square', '9:16 Story', '1.91:1 Landscape'],
      supported_formats: ['1080x1080', '1080x1920', '1080x1350', '1200x630']
    },
    {
      id: 'modern_social',
      name: 'Modern Social',
      description: 'Modular neo-brutalist bento grid with vibrant headline tile',
      category: 'Lifestyle',
      preview_placeholder_color: '#D4FF4F',
      preview_image: '/templates/modern_social.png',
      platforms: ['Instagram', 'TikTok', 'Twitter/X'],
      ratios: ['1:1 Square', '9:16 Story'],
      supported_formats: ['1080x1080', '1080x1920', '1080x1350', '1200x630']
    },
    {
      id: 'minimal_chic',
      name: 'Minimalist Chic',
      description: 'Editorial luxury layout with double hairline frame and arched product window',
      category: 'Fashion',
      preview_placeholder_color: '#FAF6EF',
      preview_image: '/templates/minimal_chic.png',
      platforms: ['Instagram', 'Facebook', 'TikTok'],
      ratios: ['1:1 Square', '9:16 Story', '4:5 Portrait'],
      supported_formats: ['1080x1080', '1080x1920', '1080x1350', '1200x630']
    },
    {
      id: 'bold_motion',
      name: 'Bold Movement',
      description: 'High-octane athletic layout with ghost typography and angled speed slashes',
      category: 'Lifestyle',
      preview_placeholder_color: '#090B10',
      preview_image: '/templates/bold_motion.png',
      platforms: ['Instagram', 'TikTok', 'Twitter/X'],
      ratios: ['1:1 Square', '9:16 Story'],
      supported_formats: ['1080x1080', '1080x1920', '1080x1350', '1200x630']
    },
    {
      id: 'fresh_gourmet',
      name: 'Fresh Gourmet',
      description: 'Artisan organic design with circular medallion frame and warm cream card',
      category: 'Food',
      preview_placeholder_color: '#1A3626',
      preview_image: '/templates/fresh_gourmet.png',
      platforms: ['Instagram', 'Facebook'],
      ratios: ['1:1 Square', '9:16 Story', '1.91:1 Landscape'],
      supported_formats: ['1080x1080', '1080x1920', '1080x1350', '1200x630']
    }
  ]
}

// ==================== 4. Projects Management ====================

export async function getProjects(params?: { q?: string; sort?: string; status?: string; template_id?: string }): Promise<ProjectData[]> {
  try {
    const query = new URLSearchParams()
    if (params?.q) query.append('q', params.q)
    if (params?.sort) query.append('sort', params.sort)
    if (params?.status && params.status !== 'all') query.append('status', params.status)
    if (params?.template_id && params.template_id !== 'all') query.append('template_id', params.template_id)

    const url = `${API_BASE}/projects${query.toString() ? `?${query.toString()}` : ''}`
    const res = await fetch(url, { headers: getAuthHeaders() })
    if (res.ok) {
      return await res.json()
    }
  } catch (err) {
    console.warn('[AdCraft API] Projects fetch error:', err)
  }
  return []
}

export async function getProject(projectId: string): Promise<ProjectData | null> {
  try {
    const res = await fetch(`${API_BASE}/projects/${projectId}`, { headers: getAuthHeaders() })
    if (res.ok) {
      return await res.json()
    }
  } catch (err) {
    console.warn(`[AdCraft API] Error loading project ${projectId}:`, err)
  }
  return null
}

export async function saveProject(data: Partial<ProjectData>): Promise<ProjectData> {
  const res = await fetch(`${API_BASE}/projects`, {
    method: 'POST',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify(data)
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err?.detail?.message || err?.error?.message || 'Failed to save project.')
  }
  return await res.json()
}

export async function updateProject(projectId: string, data: Partial<ProjectData>): Promise<ProjectData> {
  const res = await fetch(`${API_BASE}/projects/${projectId}`, {
    method: 'PATCH',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify(data)
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err?.error?.message || 'Failed to update project.')
  }
  return await res.json()
}

export async function duplicateProject(projectId: string): Promise<ProjectData> {
  const res = await fetch(`${API_BASE}/projects/${projectId}/duplicate`, {
    method: 'POST',
    headers: getAuthHeaders()
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err?.detail?.message || err?.error?.message || 'Failed to duplicate project.')
  }
  return await res.json()
}

export async function deleteProject(projectId: string): Promise<boolean> {
  const res = await fetch(`${API_BASE}/projects/${projectId}`, {
    method: 'DELETE',
    headers: getAuthHeaders()
  })
  return res.ok || res.status === 204
}

export async function batchDeleteProjects(projectIds: string[]): Promise<number> {
  const res = await fetch(`${API_BASE}/projects/batch-delete`, {
    method: 'POST',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify({ project_ids: projectIds })
  })
  if (!res.ok) throw new Error('Batch delete failed.')
  const data = await res.json()
  return data.deleted_count ?? 0
}

export async function batchUpdateProjectStatus(projectIds: string[], status: string): Promise<number> {
  const res = await fetch(`${API_BASE}/projects/batch-status`, {
    method: 'PATCH',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify({ project_ids: projectIds, status })
  })
  if (!res.ok) throw new Error('Batch status update failed.')
  const data = await res.json()
  return data.updated_count ?? 0
}

export async function recordDownload(bannerId: string, projectId?: string, format: string = 'PNG', quality: number = 92): Promise<void> {
  try {
    const query = new URLSearchParams()
    if (projectId) query.append('project_id', projectId)
    if (format) query.append('fmt', format)
    if (format.toUpperCase() === 'JPG') query.append('quality', String(quality))

    await fetch(`${API_BASE}/banners/download/${bannerId}${query.toString() ? `?${query.toString()}` : ''}`)
  } catch (err) {
    console.warn('[AdCraft API] Record download error:', err)
  }
}

export function getBannerDownloadUrl(bannerId: string, projectId?: string, format: string = 'PNG', quality: number = 92): string {
  const query = new URLSearchParams()
  if (projectId) query.append('project_id', projectId)
  if (format) query.append('fmt', format)
  if (format.toUpperCase() === 'JPG') query.append('quality', String(quality))
  return `${API_BASE}/banners/download/${bannerId}${query.toString() ? `?${query.toString()}` : ''}`
}

// ==================== 5. Brand Kit ====================

export async function getBrandKit(): Promise<BrandKitData> {
  try {
    const res = await fetch(`${API_BASE}/brand-kit`, { headers: getAuthHeaders() })
    if (res.ok) {
      return await res.json()
    }
  } catch (err) {
    console.warn('[AdCraft API] Brand kit fetch error:', err)
  }
  return {
    id: 'default',
    brand_name: 'Aura Labs',
    website: 'auralabs.com',
    logo_url: '',
    colors: ['#17213D', '#F0FF6B', '#EEE9DE', '#5B5FEF'],
    headline_font: 'Inter Bold',
    body_font: 'Inter Regular',
    default_cta: 'Shop Now',
    updated_at: new Date().toISOString()
  }
}

export async function saveBrandKit(data: Partial<BrandKitData>): Promise<BrandKitData> {
  const res = await fetch(`${API_BASE}/brand-kit`, {
    method: 'PUT',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify(data)
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err?.error?.message || 'Failed to save brand kit.')
  }
  return await res.json()
}

export async function uploadBrandLogo(file: File): Promise<BrandKitData> {
  const formData = new FormData()
  formData.append('file', file)

  const res = await fetch(`${API_BASE}/brand-kit/logo`, {
    method: 'POST',
    headers: getAuthHeaders(),
    body: formData
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err?.error?.message || err?.detail?.message || 'Failed to upload logo.')
  }
  return await res.json()
}

export async function removeBrandLogo(): Promise<BrandKitData> {
  const res = await fetch(`${API_BASE}/brand-kit/logo`, {
    method: 'DELETE',
    headers: getAuthHeaders()
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err?.error?.message || err?.detail?.message || 'Failed to remove logo.')
  }
  return await res.json()
}

// ==================== 6. Settings ====================

export async function getSettings(): Promise<SettingsData> {
  try {
    const res = await fetch(`${API_BASE}/settings`, { headers: getAuthHeaders() })
    if (res.ok) {
      return await res.json()
    }
  } catch (err) {
    console.warn('[AdCraft API] Settings fetch error:', err)
  }
  return {
    id: 'default',
    first_name: 'Aezad',
    last_name: 'Ali',
    email: 'aezad@auralabs.com',
    role: 'Marketing Manager',
    avatar_url: '',
    default_tone: 'Confident & modern',
    default_language: 'English (US)',
    default_format: '1080x1080',
    default_template: 'product_focus',
    notify_product_updates: true,
    notify_generation_complete: true,
    updated_at: new Date().toISOString()
  }
}

export async function saveSettings(data: Partial<SettingsData>): Promise<SettingsData> {
  const res = await fetch(`${API_BASE}/settings`, {
    method: 'PUT',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify(data)
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err?.error?.message || 'Failed to update settings.')
  }
  return await res.json()
}

export async function uploadUserAvatar(file: File): Promise<SettingsData> {
  const formData = new FormData()
  formData.append('file', file)

  const res = await fetch(`${API_BASE}/settings/avatar`, {
    method: 'POST',
    headers: getAuthHeaders(),
    body: formData
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err?.error?.message || err?.detail?.message || 'Failed to upload avatar.')
  }
  return await res.json()
}

export async function removeUserAvatar(): Promise<SettingsData> {
  const res = await fetch(`${API_BASE}/settings/avatar`, {
    method: 'DELETE',
    headers: getAuthHeaders()
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err?.error?.message || err?.detail?.message || 'Failed to remove avatar.')
  }
  return await res.json()
}

// ==================== 7. Notifications ====================

export async function getNotifications(): Promise<NotificationData[]> {
  try {
    const res = await fetch(`${API_BASE}/notifications`, { headers: getAuthHeaders() })
    if (res.ok) {
      return await res.json()
    }
  } catch (err) {
    console.warn('[AdCraft API] Notifications fetch error:', err)
  }
  return []
}

export async function markNotificationRead(id: string): Promise<void> {
  try {
    await fetch(`${API_BASE}/notifications/${id}/read`, { method: 'PATCH', headers: getAuthHeaders() })
  } catch (err) {
    console.warn('[AdCraft API] Mark read error:', err)
  }
}

export async function markAllNotificationsRead(): Promise<void> {
  try {
    await fetch(`${API_BASE}/notifications/read-all`, { method: 'POST', headers: getAuthHeaders() })
  } catch (err) {
    console.warn('[AdCraft API] Mark all read error:', err)
  }
}

// ==================== 8. Analytics & Dashboard ====================

export async function getDashboardStats(): Promise<DashboardStatsData> {
  try {
    const res = await fetch(`${API_BASE}/analytics/dashboard`, { headers: getAuthHeaders() })
    if (res.ok) {
      return await res.json()
    }
  } catch (err) {
    console.warn('[AdCraft API] Analytics fetch error:', err)
  }
  return {
    total_projects: 3,
    ads_generated: 12,
    total_downloads: 4,
    monthly_usage_current: 3,
    monthly_usage_limit: 5,
    recent_projects: []
  }
}

// ==================== 9. Authentication ====================

export async function signupAccount(payload: {
  full_name: string
  email: string
  password: string
  role?: string
}): Promise<AuthResponseData> {
  const res = await fetch(`${API_BASE}/auth/signup`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(data?.detail?.message || data?.error?.message || 'Sign up failed. Please try again.')
  }
  return data
}

export async function loginAccount(payload: {
  email: string
  password: string
}): Promise<AuthResponseData> {
  const res = await fetch(`${API_BASE}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(data?.detail?.message || data?.error?.message || 'Invalid email or password.')
  }
  return data
}

export async function getCurrentUser(token: string): Promise<AuthUserData | null> {
  try {
    const res = await fetch(`${API_BASE}/auth/me`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    if (res.ok) {
      return await res.json()
    }
  } catch (err) {
    console.warn('[AdCraft API] Auth check failed:', err)
  }
  return null
}

export async function logoutAccount(token?: string | null): Promise<void> {
  try {
    if (!token) return
    await fetch(`${API_BASE}/auth/logout`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` }
    })
  } catch (err) {
    console.warn('[AdCraft API] Logout error:', err)
  }
}

// ==================== 10. Admin Workstation (RBAC) ====================

export async function getAdminOverview(): Promise<AdminOverviewData> {
  const res = await fetch(`${API_BASE}/admin/overview`, { headers: getAuthHeaders() })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(data?.detail?.message || 'Admin access required.')
  }
  return data
}

export async function updateAdminUserRole(userId: string, role: string): Promise<void> {
  const res = await fetch(`${API_BASE}/admin/users/${userId}/role`, {
    method: 'PATCH',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify({ role })
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(data?.detail?.message || 'Failed to update user role.')
  }
}

export async function deleteAdminUser(userId: string): Promise<void> {
  const res = await fetch(`${API_BASE}/admin/users/${userId}`, {
    method: 'DELETE',
    headers: getAuthHeaders()
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(data?.detail?.message || 'Failed to remove user.')
  }
}

// ==================== 11. Billing & Stripe Payments ====================

export async function getBillingStatus(): Promise<BillingStatusData> {
  const res = await fetch(`${API_BASE}/billing/status`, { headers: getAuthHeaders() })
  if (!res.ok) {
    throw new Error('Failed to load billing status.')
  }
  return await res.json()
}

export async function createStripeCheckoutSession(plan: string = 'premium'): Promise<CheckoutSessionResponse> {
  const res = await fetch(`${API_BASE}/billing/create-checkout-session`, {
    method: 'POST',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify({ plan })
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(data?.detail?.message || 'Unable to start Stripe Checkout.')
  }
  return data
}

export async function verifyStripeSession(sessionId: string): Promise<BillingStatusData> {
  const res = await fetch(`${API_BASE}/billing/verify-session`, {
    method: 'POST',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify({ session_id: sessionId })
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(data?.detail?.message || 'Failed to verify payment session.')
  }
  return data
}

export async function demoUpgradePlan(): Promise<BillingStatusData> {
  const res = await fetch(`${API_BASE}/billing/demo-upgrade`, {
    method: 'POST',
    headers: getAuthHeaders()
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(data?.detail?.message || 'Demo upgrade is disabled.')
  }
  return data
}

export async function cancelSubscriptionPlan(): Promise<BillingStatusData> {
  const res = await fetch(`${API_BASE}/billing/cancel`, {
    method: 'POST',
    headers: getAuthHeaders()
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(data?.detail?.message || 'Failed to cancel subscription.')
  }
  return data
}

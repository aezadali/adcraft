'use client'

import { useMemo, useState, useEffect, useRef } from 'react'
import LandingPage from '@/components/LandingPage'
import {
  scrapeProductUrl,
  generateAdCopies,
  generateBanner,
  getTemplates,
  getProjects,
  getProject,
  saveProject,
  updateProject,
  duplicateProject,
  deleteProject,
  batchDeleteProjects,
  batchUpdateProjectStatus,
  recordDownload,
  getBrandKit,
  saveBrandKit,
  uploadBrandLogo,
  removeBrandLogo,
  getSettings,
  saveSettings,
  uploadUserAvatar,
  removeUserAvatar,
  getBannerDownloadUrl,
  getNotifications,
  markNotificationRead,
  markAllNotificationsRead,
  getDashboardStats,
  AUTH_TOKEN_KEY,
  AUTH_USER_KEY,
  getCurrentUser,
  logoutAccount,
  getAdminOverview,
  updateAdminUserRole,
  deleteAdminUser,
  AdminOverviewData,
  getBillingStatus,
  createStripeCheckoutSession,
  verifyStripeSession,
  demoUpgradePlan,
  cancelSubscriptionPlan,
  BillingStatusData,
  ScrapedProductData,
  AdCopyVariationData,
  BannerResponseData,
  ProjectData,
  TemplateData,
  BrandKitData,
  SettingsData,
  NotificationData,
  DashboardStatsData,
  AuthUserData,
  AuthResponseData
} from '@/lib/api'

type IconName =
  | 'home'
  | 'sparkles'
  | 'folder'
  | 'layout'
  | 'palette'
  | 'card'
  | 'settings'
  | 'plus'
  | 'arrow'
  | 'search'
  | 'bell'
  | 'chevron'
  | 'more'
  | 'download'
  | 'copy'
  | 'heart'
  | 'refresh'
  | 'edit'
  | 'undo'
  | 'redo'
  | 'eye'
  | 'layers'
  | 'image'
  | 'type'
  | 'shapes'
  | 'check'
  | 'link'
  | 'upload'
  | 'menu'
  | 'x'
  | 'grid'
  | 'list'
  | 'filter'
  | 'external'
  | 'save'
  | 'trash'
  | 'shield'

const paths: Record<IconName, React.ReactNode> = {
  home: <><path d="m3 11 9-8 9 8"/><path d="M5 10v10h14V10"/><path d="M9 20v-6h6v6"/></>,
  sparkles: <><path d="m12 3-1.2 3.3L7.5 7.5l3.3 1.2L12 12l1.2-3.3 3.3-1.2-3.3-1.2L12 3Z"/><path d="m19 14-.8 2.2L16 17l2.2.8L19 20l.8-2.2L22 17l-2.2-.8L19 14Z"/><path d="m5 14-.8 2.2L2 17l2.2.8L5 20l.8-2.2L8 17l-2.2-.8L5 14Z"/></>,
  folder: <><path d="M3 6h7l2 2h9v11H3z"/><path d="M3 6V4h7l2 2"/></>,
  layout: <><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/></>,
  palette: <><path d="M12 3a9 9 0 1 0 0 18h1.5a2 2 0 0 0 0-4H12a2 2 0 0 1 0-4h5a4 4 0 0 0 4-4c0-3.3-4-6-9-6Z"/><circle cx="7.5" cy="9" r=".8"/><circle cx="10" cy="6.5" r=".8"/><circle cx="14" cy="6.5" r=".8"/></>,
  card: <><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18M7 15h4"/></>,
  settings: <><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.9l.1.1-2.8 2.8-.1-.1a1.7 1.7 0 0 0-1.9-.3 1.7 1.7 0 0 0-1 1.6v.2h-4V21a1.7 1.7 0 0 0-1-1.6 1.7 1.7 0 0 0-1.9.3l-.1.1L4.2 17l.1-.1a1.7 1.7 0 0 0 .3-1.9A1.7 1.7 0 0 0 3 14H2.8v-4H3a1.7 1.7 0 0 0 1.6-1 1.7 1.7 0 0 0-.3-1.9L4.2 7 7 4.2l.1.1a1.7 1.7 0 0 0 1.9.3A1.7 1.7 0 0 0 10 3v-.2h4V3a1.7 1.7 0 0 0 1 1.6 1.7 1.7 0 0 0 1.9-.3l.1-.1L19.8 7l-.1.1a1.7 1.7 0 0 0-.3 1.9 1.7 1.7 0 0 0 1.6 1h.2v4H21a1.7 1.7 0 0 0-1.6 1Z"/></>,
  plus: <path d="M12 5v14M5 12h14"/>,
  arrow: <><path d="M5 12h14"/><path d="m14 7 5 5-5 5"/></>,
  search: <><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></>,
  bell: <><path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9"/><path d="M10 21h4"/></>,
  chevron: <path d="m8 10 4 4 4-4"/>,
  more: <><circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/></>,
  download: <><path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M4 20h16"/></>,
  copy: <><rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V4H4v12h4"/></>,
  heart: <path d="M20.8 4.6a5.4 5.4 0 0 0-7.6 0L12 5.8l-1.2-1.2a5.4 5.4 0 0 0-7.6 7.6L12 21l8.8-8.8a5.4 5.4 0 0 0 0-7.6Z"/>,
  refresh: <><path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 4v7h-7"/></>,
  edit: <><path d="m4 20 4.5-1 10-10a2 2 0 0 0-3-3l-10 10L4 20Z"/><path d="m14 7 3 3"/></>,
  undo: <><path d="M9 7 4 12l5 5"/><path d="M4 12h10a6 6 0 0 1 6 6"/></>,
  redo: <><path d="m15 7 5 5-5 5"/><path d="M20 12H10a6 6 0 0 0-6 6"/></>,
  eye: <><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12Z"/><circle cx="12" cy="12" r="2.5"/></>,
  layers: <><path d="m12 2 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5"/><path d="m3 17 9 5 9-5"/></>,
  image: <><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-5-5L5 21"/></>,
  type: <><path d="M5 4h14M12 4v16M8 20h8"/></>,
  shapes: <><circle cx="8" cy="8" r="5"/><rect x="11" y="11" width="10" height="10" rx="1"/></>,
  check: <path d="m5 12 4 4L19 6"/>,
  link: <><path d="M10 13a5 5 0 0 0 7.1 0l2-2a5 5 0 0 0-7.1-7.1l-1.1 1.1"/><path d="M14 11a5 5 0 0 0-7.1 0l-2 2A5 5 0 0 0 12 20.1l1.1-1.1"/></>,
  upload: <><path d="M12 16V4"/><path d="m7 9 5-5 5 5"/><path d="M4 20h16"/></>,
  menu: <><path d="M4 7h16M4 12h16M4 17h16"/></>,
  x: <><path d="m6 6 12 12M18 6 6 18"/></>,
  grid: <><rect x="4" y="4" width="6" height="6"/><rect x="14" y="4" width="6" height="6"/><rect x="4" y="14" width="6" height="6"/><rect x="14" y="14" width="6" height="6"/></>,
  list: <><path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4" cy="6" r="1"/><circle cx="4" cy="12" r="1"/><circle cx="4" cy="18" r="1"/></>,
  filter: <path d="M3 5h18l-7 8v6l-4 2v-8L3 5Z"/>,
  external: <><path d="M14 4h6v6M20 4l-9 9"/><path d="M18 13v7H4V6h7"/></>,
  save: <><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></>,
  trash: <><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></>,
  shield: <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/>
}

function Icon({ name, size = 18 }: { name: IconName; size?: number }) {
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[name]}</svg>
}

function Button({ children, variant = 'primary', icon, onClick, disabled = false, className = '' }: { children?: React.ReactNode; variant?: 'primary' | 'secondary' | 'ghost' | 'dark'; icon?: IconName; onClick?: () => void; disabled?: boolean; className?: string }) {
  return <button className={`btn btn-${variant} ${className}`} onClick={onClick} disabled={disabled}>{icon && <Icon name={icon} size={17}/>} {children}</button>
}

function Badge({ children, tone = 'neutral' }: { children: React.ReactNode; tone?: 'neutral' | 'purple' | 'green' | 'orange' }) {
  return <span className={`badge badge-${tone}`}>{children}</span>
}

const productImage = 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixlib=rb-4.1.0&q=85&w=1200'
const secondImage = 'https://images.unsplash.com/photo-1618366712010-f4ae9c647dcb?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixlib=rb-4.1.0&q=85&w=900'

const defaultProduct: ScrapedProductData = {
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
  product_images: [productImage, secondImage],
  target_audience: 'Remote professionals, creators and frequent travelers aged 25–45',
  scrape_status: 'success'
}

const defaultCopies: AdCopyVariationData[] = [
  { id: 1, angle: 'Problem–Solution', headline: 'Your focus deserves better.', body: 'Block the noise. Find your flow. Aura Pro adapts to your world with intelligent noise cancellation and studio-grade sound.', cta: 'Shop Now', supporting_text: 'Work without distractions — wherever work takes you.' },
  { id: 2, angle: 'FOMO', headline: 'The headphones everyone’s talking about.', body: 'Your playlist has been waiting. Join thousands upgrading to 40-hour sound, cloud-soft comfort, and a quieter world.', cta: 'Shop Now', supporting_text: 'Don’t miss the sound upgrade of the year.' },
  { id: 3, angle: 'Testimonial', headline: '“I forgot I was wearing them.”', body: 'That’s what creators say after a full workday in Aura Pro. Premium comfort meets powerful, adaptive sound.', cta: 'Shop Now', supporting_text: 'Designed for deep work. Loved all day.' },
  { id: 4, angle: 'Benefits-focused', headline: 'More focus. More music. Less charging.', body: 'Get 40 hours of immersive audio, all-day comfort, and adaptive noise control in one beautifully considered design.', cta: 'Shop Now', supporting_text: 'Everything you need to stay in your zone.' },
  { id: 5, angle: 'Emotional appeal', headline: 'Make space for what moves you.', body: 'Some moments deserve your full attention. Aura Pro brings every note closer and lets the rest of the world fade away.', cta: 'Shop Now', supporting_text: 'Hear more. Feel more.' },
  { id: 6, angle: 'Social proof', headline: 'The new standard for focused work.', body: 'Trusted by 12,000+ creators and professionals who want exceptional sound without the constant interruptions.', cta: 'Shop Now', supporting_text: 'Rated 4.9 by people who live in their headphones.' },
  { id: 7, angle: 'Promotional offer', headline: 'Premium sound. Launch-week price.', body: 'Meet Aura Pro and save 15% this week only. Immersive sound, 40-hour battery, and shipping on us.', cta: 'Shop Now', supporting_text: 'Your best listening experience starts now.' },
  { id: 8, angle: 'Curiosity', headline: 'What does focus sound like?', body: 'It sounds like your favorite track with nothing in the way. Discover adaptive quiet designed around you.', cta: 'Shop Now', supporting_text: 'Put them on. Tune everything else out.' },
  { id: 9, angle: 'Feature-focused', headline: '40 hours. Zero distractions.', body: 'Adaptive noise cancellation responds in real time while spatial drivers reveal details you’ve never heard before.', cta: 'Shop Now', supporting_text: 'Serious technology. Effortless listening.' },
  { id: 10, angle: 'Direct response', headline: 'Upgrade your everyday audio.', body: 'Stop settling for short battery life and uncomfortable headphones. Switch to Aura Pro today and hear the difference.', cta: 'Shop Now', supporting_text: 'Order now with free 2-day shipping.' }
]

const navItems: { id: Screen; label: string; icon: IconName }[] = [
  { id: 'dashboard', label: 'Dashboard', icon: 'home' },
  { id: 'create', label: 'Create Ad', icon: 'sparkles' },
  { id: 'projects', label: 'My Projects', icon: 'folder' },
  { id: 'templates', label: 'Templates', icon: 'layout' },
  { id: 'brand', label: 'Brand Kit', icon: 'palette' },
  { id: 'billing', label: 'Billing', icon: 'card' },
  { id: 'settings', label: 'Settings', icon: 'settings' },
]

type Screen = 'dashboard' | 'create' | 'copies' | 'studio' | 'projects' | 'templates' | 'brand' | 'billing' | 'settings' | 'admin' | 'landing'

function Logo({ className }: { className?: string }) {
  return (
    <div className={`logo ${className || ''}`}>
      <img
        src="/logo.png"
        alt="AdCraft AI"
        className="app-logo-image"
      />
    </div>
  )
}

function Sidebar({
  screen,
  setScreen,
  open,
  close,
  stats,
  settings,
  authUser,
  onLogout
}: {
  screen: Screen
  setScreen: (s: Screen) => void
  open: boolean
  close: () => void
  stats: DashboardStatsData | null
  settings: SettingsData | null
  authUser: AuthUserData | null
  onLogout: () => void
}) {
  const currentUsage = stats ? stats.monthly_usage_current : 0
  const limitUsage = stats ? stats.monthly_usage_limit : 5
  const isUnlimited = limitUsage === 0
  const remaining = isUnlimited ? null : Math.max(0, limitUsage - currentUsage)
  const pct = isUnlimited ? 100 : (stats ? Math.min(100, Math.round((currentUsage / limitUsage) * 100)) : 0)

  const userName = authUser?.full_name || (settings ? `${settings.first_name} ${settings.last_name}`.trim() : 'Aezad Ali')
  const initials = userName
    ? userName.split(' ').filter(Boolean).slice(0, 2).map(p => p[0].toUpperCase()).join('')
    : 'AA'
  const userRole = authUser?.role || settings?.role || 'Free plan'

  return <aside className={`sidebar ${open ? 'sidebar-open' : ''}`}>
    <div className="sidebar-head"><Logo/><button className="icon-btn mobile-only" onClick={close} aria-label="Close menu"><Icon name="x"/></button></div>
    <nav className="nav">
      <div className="nav-label">Workspace</div>
      {navItems.slice(0, 5).map(item => <button key={item.id} className={`nav-item ${screen === item.id ? 'active' : ''}`} onClick={() => { setScreen(item.id); close() }}><Icon name={item.icon}/><span>{item.label}</span>{item.id === 'create' && <span className="nav-plus">+</span>}</button>)}
      <div className="nav-label nav-label-space">Manage</div>
      {navItems.slice(5).map(item => <button key={item.id} className={`nav-item ${screen === item.id ? 'active' : ''}`} onClick={() => { setScreen(item.id); close() }}><Icon name={item.icon}/><span>{item.label}</span></button>)}
      {(authUser?.role || '').trim().toLowerCase() === 'admin' && (
        <button className={`nav-item ${screen === 'admin' ? 'active' : ''}`} onClick={() => { setScreen('admin'); close() }}>
          <Icon name="shield"/><span>Admin Portal</span>
        </button>
      )}
    </nav>
    <div className="sidebar-bottom">
      <div className="usage-mini">
        <div className="usage-row"><span>Monthly usage</span><b>{isUnlimited ? `${currentUsage} / ∞` : `${currentUsage} of ${limitUsage}`}</b></div>
        <div className="progress"><i style={{ width: `${pct}%` }}/></div>
        <p>{isUnlimited ? 'Premium — Unlimited ad sets' : `${remaining} ad set${remaining !== 1 ? 's' : ''} remaining`}</p>
        <button onClick={() => setScreen('billing')}>{isUnlimited ? 'Manage plan' : 'Upgrade plan'} <Icon name="arrow" size={14}/></button>
      </div>
      <div className="account" onClick={() => setScreen('settings')} style={{ cursor: 'pointer' }}>
        <span className="avatar" style={{ overflow: 'hidden' }}>
          {settings?.avatar_url ? (
            <img src={settings.avatar_url} alt={userName} style={{ width: '100%', height: '100%', objectFit: 'cover' }}/>
          ) : initials}
        </span>
        <span><b>{userName}</b><small>{userRole}</small></span>
        <Icon name="more"/>
      </div>
      <button
        type="button"
        onClick={onLogout}
        style={{
          marginTop: '8px',
          width: '100%',
          padding: '8px 10px',
          borderRadius: '8px',
          border: '1px solid var(--line)',
          background: 'var(--surface)',
          color: 'var(--muted)',
          fontSize: '12px',
          fontWeight: 600,
          cursor: 'pointer',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '6px'
        }}
      >
        <Icon name="external" size={14}/> Log Out
      </button>
    </div>
  </aside>
}

function Topbar({
  title,
  openMenu,
  setScreen,
  notifications,
  onRefreshNotifications,
  onSearchSelect,
  onLogout
}: {
  title: string
  openMenu: () => void
  setScreen: (s: Screen) => void
  notifications: NotificationData[]
  onRefreshNotifications: () => void
  onSearchSelect: (query: string) => void
  onLogout: () => void
}) {
  const [notifOpen, setNotifOpen] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const notifRef = useRef<HTMLDivElement>(null)
  const unreadCount = notifications.filter(n => !n.read).length

  useEffect(() => {
    if (!notifOpen) return
    const handleOutside = (e: MouseEvent) => {
      if (notifRef.current && !notifRef.current.contains(e.target as Node)) {
        setNotifOpen(false)
      }
    }
    document.addEventListener('mousedown', handleOutside)
    return () => document.removeEventListener('mousedown', handleOutside)
  }, [notifOpen])

  const handleMarkAll = async () => {
    await markAllNotificationsRead()
    onRefreshNotifications()
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      onSearchSelect(searchQuery.trim())
    }
  }

  return <header className="topbar">
    <div className="topbar-title">
      <button className="icon-btn mobile-only" onClick={openMenu} aria-label="Open menu"><Icon name="menu"/></button>
      <span>{title}</span>
    </div>
    <div className="top-actions">
      <div className="search-pill" style={{ position: 'relative' }}>
        <Icon name="search"/>
        <input
          placeholder="Search projects..."
          value={searchQuery}
          onChange={e => setSearchQuery(e.target.value)}
          onKeyDown={handleKeyDown}
          style={{ border: 'none', background: 'transparent', outline: 'none', width: '100%', fontSize: '12px' }}
        />
        <kbd>↵</kbd>
      </div>

      <div style={{ position: 'relative' }} ref={notifRef}>
        <button className="icon-btn notification" onClick={() => setNotifOpen(!notifOpen)} aria-label="Notifications">
          <Icon name="bell"/>
          {unreadCount > 0 && <i></i>}
        </button>

        {notifOpen && (
          <div style={{
            position: 'absolute',
            top: '46px',
            right: 0,
            width: '320px',
            background: 'var(--surface)',
            border: '1px solid var(--line)',
            borderRadius: '12px',
            boxShadow: 'var(--shadow)',
            zIndex: 50,
            padding: '12px'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--line)', paddingBottom: '8px', marginBottom: '8px' }}>
              <b>Notifications {unreadCount > 0 && <Badge tone="purple">{unreadCount} new</Badge>}</b>
              {unreadCount > 0 && (
                <button className="text-btn" onClick={handleMarkAll} style={{ fontSize: '11px', color: 'var(--primary)' }}>
                  Mark all as read
                </button>
              )}
            </div>
            <div style={{ maxHeight: '260px', overflowY: 'auto', display: 'grid', gap: '8px' }}>
              {notifications.length === 0 ? (
                <p style={{ color: 'var(--muted)', fontSize: '12px', textAlign: 'center', padding: '16px 0' }}>No notifications yet</p>
              ) : (
                notifications.slice(0, 6).map(n => (
                  <div
                    key={n.id}
                    onClick={async () => {
                      if (!n.read) {
                        await markNotificationRead(n.id)
                        onRefreshNotifications()
                      }
                      if (n.link) {
                        if (n.link.includes('studio')) setScreen('studio')
                        else if (n.link.includes('brand')) setScreen('brand')
                        else if (n.link.includes('template')) setScreen('templates')
                        else if (n.link.includes('setting')) setScreen('settings')
                        else setScreen('projects')
                        setNotifOpen(false)
                      }
                    }}
                    style={{
                      padding: '8px',
                      borderRadius: '8px',
                      background: n.read ? 'transparent' : 'var(--primary-soft)',
                      cursor: 'pointer',
                      fontSize: '12px'
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <b>{n.title}</b>
                      {!n.read && <span style={{ width: '6px', height: '6px', background: 'var(--primary)', borderRadius: '50%' }}/>}
                    </div>
                    <p style={{ margin: '2px 0', color: 'var(--muted)', fontSize: '11px' }}>{n.message}</p>
                    <small style={{ color: 'var(--faint)', fontSize: '10px' }}>{new Date(n.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</small>
                  </div>
                ))
              )}
            </div>
          </div>
        )}
      </div>

      <Button variant="secondary" icon="external" onClick={onLogout}>Log Out</Button>
      <Button icon="plus" onClick={() => setScreen('create')}>Create New Ad</Button>
    </div>
  </header>
}

function Dashboard({
  setScreen,
  stats,
  settings,
  onOpenProject
}: {
  setScreen: (s: Screen) => void
  stats: DashboardStatsData | null
  settings: SettingsData | null
  onOpenProject: (proj: ProjectData) => void
}) {
  const firstName = settings?.first_name || 'Aezad'
  const isLoaded = !!stats
  const totalProjects = stats ? stats.total_projects : 0
  const adsGenerated = stats ? stats.ads_generated : 0
  const totalDownloads = stats ? stats.total_downloads : 0
  const currentUsage = stats ? stats.monthly_usage_current : 0
  const limitUsage = stats ? stats.monthly_usage_limit : 5
  const isUnlimited = limitUsage === 0
  const remaining = isUnlimited ? null : Math.max(0, limitUsage - currentUsage)

  const recentList = stats?.recent_projects || []

  return <div className="page dashboard">
    <section className="welcome">
      <div>
        <Badge tone="purple"><Icon name="sparkles" size={13}/> AI creative workspace</Badge>
        <h1>Good morning, {firstName}</h1>
        <p>Turn your next product into a scroll-stopping campaign.</p>
      </div>
      <div className="welcome-art">
        <span/>
        <span/>
        <div className="welcome-logo-badge">
          <img src="/logo-icon.png" alt="AdCraft AI" className="welcome-logo-img"/>
        </div>
      </div>
    </section>

    <section className="stats-grid">
      <article className="stat-card">
        <div className="stat-icon"><Icon name="folder"/></div>
        <div>
          <p>Total projects</p>
          <strong>{isLoaded ? totalProjects : '...'}</strong>
          <small>Saved campaigns</small>
        </div>
        <span className="stat-chart">{[3,5,4,7,6,9,8].map((h,i)=><i key={i} style={{height:`${h*3}px`}}/>)}</span>
      </article>

      <article className="stat-card">
        <div className="stat-icon"><Icon name="sparkles"/></div>
        <div>
          <p>Ads generated</p>
          <strong>{isLoaded ? adsGenerated : '...'}</strong>
          <small>Active creatives</small>
        </div>
        <span className="stat-chart">{[4,6,5,8,7,10,9].map((h,i)=><i key={i} style={{height:`${h*3}px`}}/>)}</span>
      </article>

      <article className="stat-card">
        <div className="stat-icon"><Icon name="download"/></div>
        <div>
          <p>Total downloads</p>
          <strong>{isLoaded ? totalDownloads : '...'}</strong>
          <small>Exported assets</small>
        </div>
        <span className="stat-chart">{[2,4,3,6,5,8,7].map((h,i)=><i key={i} style={{height:`${h*3}px`}}/>)}</span>
      </article>

      <article className="stat-card quota-card">
        <div className="quota-ring"><span>{isLoaded ? currentUsage : 0}<small>{isUnlimited ? '/∞' : `/${limitUsage}`}</small></span></div>
        <div>
          <p>Monthly usage</p>
          <strong>{isLoaded ? (isUnlimited ? 'Unlimited' : `${remaining} sets left`) : '...'}</strong>
          <small>{isUnlimited ? 'Premium plan active' : 'Resets 1st of month'}</small>
        </div>
        <button onClick={() => setScreen('billing')}>{isUnlimited ? 'Manage' : 'Upgrade'}</button>
      </article>
    </section>

    <section className="dashboard-grid">
      <div className="panel recent-panel">
        <div className="panel-head">
          <div><h2>Recent projects</h2><p>Pick up where you left off</p></div>
          <button onClick={() => setScreen('projects')}>View all <Icon name="arrow" size={15}/></button>
        </div>
        <div className="project-list">
          {!isLoaded ? (
            <p style={{ padding: '24px', color: 'var(--muted)', textAlign: 'center' }}>Loading recent projects...</p>
          ) : recentList.length === 0 ? (
            <p style={{ padding: '24px', color: 'var(--muted)', textAlign: 'center' }}>No projects yet. Create your first ad campaign!</p>
          ) : (
            recentList.map((p) => (
              <button
                className="project-row"
                key={p.id}
                onClick={() => onOpenProject(p)}
              >
                <img
                  src={p.banner_base64 || p.banner_url || p.selected_image || p.product_images?.[0] || productImage}
                  alt={p.name}
                  onError={(e) => {
                    const img = e.currentTarget
                    if (img.src !== productImage) img.src = productImage
                  }}
                />
                <span className="project-info">
                  <b>{p.name}</b>
                  <small>{p.selected_format} · {p.selected_template_id}</small>
                </span>
                <Badge tone={p.status === 'Ready' ? 'green' : 'orange'}>{p.status}</Badge>
                <Icon name="chevron"/>
              </button>
            ))
          )}
        </div>
      </div>

      <div className="panel quick-panel">
        <div className="panel-head"><div><h2>Quick start</h2><p>Your campaign in four steps</p></div><span className="step-count">01 / 04</span></div>
        <button className="quick-main" onClick={() => setScreen('create')}>
          <span className="quick-icon"><Icon name="link"/></span>
          <span><small>STEP 01</small><b>Paste your product URL</b><p>We’ll extract images, pricing and key benefits.</p></span>
          <span className="round-arrow"><Icon name="arrow"/></span>
        </button>
        <div className="steps-line">
          {[
            { label: 'Analyze product', target: 'create' },
            { label: 'Generate copy', target: 'copies' },
            { label: 'Create banners', target: 'studio' }
          ].map((s, i) => (
            <div key={s.label} style={{ cursor: 'pointer' }} onClick={() => setScreen(s.target as Screen)}>
              <span>0{i+2}</span>
              <p>{s.label}</p>
            </div>
          ))}
        </div>
      </div>
    </section>

    <section className="inspiration">
      <div><span>CREATIVE SPOTLIGHT</span><h2>Great ads don’t interrupt.<br/>They make people <em>pause.</em></h2></div>
      <Button variant="dark" icon="sparkles" onClick={() => setScreen('templates')}>Explore templates</Button>
    </section>
  </div>
}

function ProgressSteps({ step }: { step: number }) {
  return <div className="flow-steps">{['Add product','Review details','Generate copy','Design banner'].map((label,i)=><div className={i+1 <= step ? 'done' : ''} key={label}><span>{i+1 < step ? <Icon name="check" size={14}/> : i+1}</span><p>{label}</p>{i<3&&<i/>}</div>)}</div>
}

export interface BannerGenerateOptions {
  template_id?: string
  format?: string
  headline?: string
  cta?: string
  body?: string
  image?: string
  price?: string
  hidden_layers?: string[]
  custom_colors?: string[]
}

interface CampaignContextProps {
  product: ScrapedProductData
  setProduct: (p: ScrapedProductData) => void
  selectedImage: string
  setSelectedImage: (img: string) => void
  copies: AdCopyVariationData[]
  setCopies: (c: AdCopyVariationData[]) => void
  selectedCopyIndex: number
  setSelectedCopyIndex: (idx: number) => void
  templateId: string
  setTemplateId: (id: string) => void
  format: string
  setFormat: (fmt: string) => void
  bannerResult: BannerResponseData | null
  setBannerResult: (b: BannerResponseData | null) => void
  triggerBannerGeneration: (opts?: BannerGenerateOptions) => Promise<void>
  bannerLoading: boolean
  bannerError: string | null
  currentProjectId: string | null
  setCurrentProjectId: (id: string | null) => void
  currentProjectName: string
  setCurrentProjectName: (name: string) => void
  hiddenLayers: string[]
  setHiddenLayers: (layers: string[]) => void
  customColors: string[]
  setCustomColors: (colors: string[]) => void
  brandKit: BrandKitData | null
  settings: SettingsData | null
}

function CreateAd({
  setScreen,
  campaign
}: {
  setScreen: (s: Screen) => void
  campaign: CampaignContextProps
}) {
  const [analyzed, setAnalyzed] = useState(false)
  const [loading, setLoading] = useState(false)
  const [urlInput, setUrlInput] = useState('')
  const [scrapeError, setScrapeError] = useState<string | null>(null)

  const handleAnalyze = async () => {
    setLoading(true)
    setScrapeError(null)
    try {
      const data = await scrapeProductUrl(urlInput)
      const cleanB = (data.brand || '').toLowerCase().trim()
      const isBadBrand = cleanB === 'no brand' || cleanB === 'nobrand' || cleanB === 'none' || cleanB === 'store brand'
      let cleanPrice = (data.price || '').trim()
      if (cleanPrice.startsWith('$')) {
        cleanPrice = 'Rs. ' + cleanPrice.slice(1).trim()
      } else if (cleanPrice && !cleanPrice.toLowerCase().startsWith('rs') && !cleanPrice.toLowerCase().startsWith('pkr')) {
        cleanPrice = 'Rs. ' + cleanPrice
      }
      const cleanData = {
        ...data,
        brand: isBadBrand ? '' : data.brand,
        price: cleanPrice || 'Rs. 1,499'
      }
      campaign.setProduct(cleanData)
      if (data.product_images && data.product_images.length > 0) {
        campaign.setSelectedImage(data.product_images[0])
      }
      campaign.setCurrentProjectId(null)
      campaign.setCurrentProjectName(`${data.product_name} Campaign`)
      setAnalyzed(true)
    } catch (err: any) {
      setScrapeError(err.message || 'Failed to analyze product. Please check the URL.')
    } finally {
      setLoading(false)
    }
  }

  return <div className="page create-page">
    <ProgressSteps step={analyzed ? 2 : 1}/>
    {!analyzed ? <div className="create-hero">
      <Badge tone="purple"><Icon name="sparkles" size={13}/> AI product analyzer</Badge>
      <h1>What are we promoting?</h1><p>Paste a product page and we’ll turn the important details into an ad-ready brief.</p>
      <div className={`url-box ${loading ? 'loading' : ''}`}>
        <span className="url-icon"><Icon name="link"/></span>
        <div>
          <label>PRODUCT URL</label>
          <input
            value={urlInput}
            onChange={e => setUrlInput(e.target.value)}
            onKeyDown={e => {
              if (e.key === 'Enter' && !loading) {
                e.preventDefault()
                handleAnalyze()
              }
            }}
            placeholder="https://www.daraz.pk/products/..."
            aria-label="Product URL"
          />
        </div>
        <Button onClick={handleAnalyze} disabled={loading}>
          {loading ? <><span className="spinner"/> Analyzing...</> : <>Analyze Product <Icon name="arrow"/></>}
        </Button>
      </div>
      {scrapeError && (
        <div style={{ color: 'var(--danger)', marginTop: '12px', fontSize: '13px', display: 'flex', alignItems: 'center', gap: '6px' }}>
          <Icon name="x" size={14}/> {scrapeError}
        </div>
      )}
      {loading && <div className="analyze-status"><div><span className="spinner dark"/><b>Reading product page</b></div><div className="progress"><i style={{width:'68%'}}/></div><p>Finding product images, benefits and pricing...</p></div>}
      <div className="url-hint"><Icon name="check" size={15}/> Works with Shopify, Amazon, WooCommerce and most product pages</div>
      <div className="example-grid"><article><span className="mini-num">01</span><Icon name="link"/><b>Paste any product URL</b><p>Link a live product page from your store.</p></article><article><span className="mini-num">02</span><Icon name="sparkles"/><b>AI builds the brief</b><p>Review product details before creating.</p></article><article><span className="mini-num">03</span><Icon name="layout"/><b>Launch your campaign</b><p>Generate copy and polished banners.</p></article></div>
    </div> : <ProductReview setScreen={setScreen} campaign={campaign} onReanalyze={() => setAnalyzed(false)}/>}
  </div>
}

function ProductReview({
  setScreen,
  campaign,
  onReanalyze
}: {
  setScreen: (s: Screen) => void
  campaign: CampaignContextProps
  onReanalyze: () => void
}) {
  const { product, setProduct, selectedImage, setSelectedImage, setCopies, brandKit, settings } = campaign
  const [loadingCopies, setLoadingCopies] = useState(false)
  const [targetAudience, setTargetAudience] = useState(product.target_audience || 'Remote professionals, creators and frequent travelers aged 25–45')
  const [brandTone, setBrandTone] = useState(settings?.default_tone || 'Confident & modern')
  const [language, setLanguage] = useState(settings?.default_language || 'English (US)')
  const [cta, setCta] = useState(brandKit?.default_cta || 'Shop Now')
  const [creativity, setCreativity] = useState(52)
  const imageUploadRef = useRef<HTMLInputElement>(null)

  const creativityLabel = creativity < 34 ? 'Reliable' : creativity < 68 ? 'Balanced' : 'Experimental'

  const handleGenerateCopies = async () => {
    setLoadingCopies(true)
    try {
      const generated = await generateAdCopies({
        product_name: product.product_name,
        product_description: product.product_description,
        product_features: product.product_features,
        brand: product.brand || brandKit?.brand_name || '',
        price: product.price,
        target_audience: targetAudience,
        brand_tone: brandTone,
        language,
        creativity: Number((0.25 + (creativity / 100) * 0.9).toFixed(2)),
        call_to_action: cta
      })
      setCopies(generated)
      setScreen('copies')
    } catch (e) {
      console.error(e)
      setScreen('copies')
    } finally {
      setLoadingCopies(false)
    }
  }

  const primaryImg = selectedImage || (product.product_images && product.product_images.length > 0 ? product.product_images[0] : productImage)

  const handleAddImage = () => {
    const url = window.prompt("Enter image URL to add to gallery (or cancel to upload a file):")
    if (url && url.trim()) {
      const updated = [...(product.product_images || []), url.trim()]
      setProduct({ ...product, product_images: updated })
      setSelectedImage(url.trim())
    } else if (url === null) {
      imageUploadRef.current?.click()
    }
  }

  const handleImageFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    const reader = new FileReader()
    reader.onload = ev => {
      if (ev.target?.result) {
        const dataUrl = ev.target.result as string
        const updated = [dataUrl, ...(product.product_images || [])]
        setProduct({ ...product, product_images: updated })
        setSelectedImage(dataUrl)
      }
    }
    reader.readAsDataURL(file)
  }

  return <div className="review-wrap">
    <div className="review-head"><div><Badge tone="green"><Icon name="check" size={13}/> Product analyzed</Badge><h1>Review your product details</h1><p>Fine-tune the brief to help AdCraft generate stronger copy.</p></div><button className="text-btn" onClick={onReanalyze}>Re-analyze URL</button></div>
    <div className="review-grid">
      <section className="panel product-editor">
        <div className="section-title"><span>01</span><div><h2>Product information</h2><p>Extracted from your product page</p></div><Badge tone="green">Auto-filled</Badge></div>
        
        <div className="product-media">
          <img className="main-product" src={primaryImg} alt={product.product_name}/>
          <div className="thumbs">
            {product.product_images?.map((img, i) => (
              <img
                key={i}
                src={img}
                alt=""
                onClick={() => setSelectedImage(img)}
                style={{
                  cursor: 'pointer',
                  border: primaryImg === img ? '2px solid var(--primary)' : '1px solid var(--line)',
                  transform: primaryImg === img ? 'scale(1.05)' : 'none'
                }}
                title="Click to set as primary banner image"
              />
            ))}
            <input
              type="file"
              ref={imageUploadRef}
              style={{ display: 'none' }}
              accept="image/*"
              onChange={handleImageFileUpload}
            />
            <button onClick={handleAddImage}><Icon name="plus"/><span>Add image</span></button>
          </div>
        </div>

        <div className="form-grid">
          <label className="field full">
            <span>PRODUCT NAME</span>
            <input value={product.product_name} onChange={e => setProduct({ ...product, product_name: e.target.value })}/>
          </label>
          <label className="field full">
            <span>PRICE (RUPEES)</span>
            <input 
              value={product.price} 
              onChange={e => setProduct({ ...product, price: e.target.value })}
              placeholder="e.g. Rs. 1,499"
            />
          </label>
          <label className="field full">
            <span>PRODUCT DESCRIPTION</span>
            <textarea value={product.product_description} onChange={e => setProduct({ ...product, product_description: e.target.value })}/>
          </label>
        </div>

        <div className="feature-list">
          <label>KEY FEATURES & BENEFITS</label>
          {product.product_features.map((f, i) => (
            <div key={i}>
              <Icon name="check" size={15}/>
              <input value={f} onChange={e => {
                const updated = [...product.product_features]
                updated[i] = e.target.value
                setProduct({ ...product, product_features: updated })
              }}/>
              <button onClick={() => {
                const updated = product.product_features.filter((_, idx) => idx !== i)
                setProduct({ ...product, product_features: updated })
              }}><Icon name="x" size={15}/></button>
            </div>
          ))}
          <button className="add-line" onClick={() => {
            setProduct({ ...product, product_features: [...product.product_features, 'New benefit feature'] })
          }}><Icon name="plus" size={15}/> Add feature</button>
        </div>
      </section>

      <aside className="panel campaign-settings">
        <div className="section-title"><span>02</span><div><h2>Campaign settings</h2><p>Define how your ads should sound</p></div></div>
        <label className="field">
          <span>TARGET AUDIENCE</span>
          <textarea value={targetAudience} onChange={e => setTargetAudience(e.target.value)}/>
        </label>
        <label className="field">
          <span>BRAND TONE</span>
          <select value={brandTone} onChange={e => setBrandTone(e.target.value)}>
            <option>Confident & modern</option>
            <option>Playful & energetic</option>
            <option>Premium & refined</option>
          </select>
        </label>
        <label className="field">
          <span>LANGUAGE</span>
          <select value={language} onChange={e => setLanguage(e.target.value)}>
            <option>English (US)</option>
            <option>English (UK)</option>
            <option>Spanish</option>
            <option>Urdu (Roman)</option>
          </select>
        </label>
        <label className="field">
          <span>CALL TO ACTION</span>
          <select value={cta} onChange={e => setCta(e.target.value)}>
            <option>Shop Now</option>
            <option>Learn More</option>
            <option>Get Offer</option>
            <option>Order Today</option>
            <option>Claim Deal</option>
          </select>
        </label>
        <div className="creative-level">
          <div><span>CREATIVE RANGE</span><Badge tone="purple">{creativityLabel}</Badge></div>
          <input type="range" min={0} max={100} value={creativity} onChange={e => setCreativity(Number(e.target.value))}/>
          <div><small>Reliable</small><small>Experimental</small></div>
        </div>
        <Button className="full-btn" icon="sparkles" onClick={handleGenerateCopies} disabled={loadingCopies}>
          {loadingCopies ? <><span className="spinner"/> Generating...</> : 'Generate 10 Ad Copies'}
        </Button>
        <p className="button-note">Powered by Gemini AI · Generates 10 distinct marketing angles</p>
      </aside>
    </div>
  </div>
}

function CopyGenerator({
  setScreen,
  campaign
}: {
  setScreen: (s: Screen) => void
  campaign: CampaignContextProps
}) {
  const { copies, setCopies, selectedCopyIndex, setSelectedCopyIndex, product, selectedImage, triggerBannerGeneration, brandKit, settings } = campaign
  const [filter, setFilter] = useState('All angles')
  const [search, setSearch] = useState('')
  const [toneFilter, setToneFilter] = useState(settings?.default_tone || 'Confident & modern')
  const [editingCardId, setEditingCardId] = useState<number | null>(null)
  const [favoriteIds, setFavoriteIds] = useState<number[]>([])
  const [toastMsg, setToastMsg] = useState<string | null>(null)
  const [regenerating, setRegenerating] = useState(false)

  useEffect(() => {
    try {
      const saved = localStorage.getItem('adcraft_fav_copies')
      if (saved) setFavoriteIds(JSON.parse(saved))
    } catch {}
  }, [])

  const toggleFavorite = (id: number) => {
    setFavoriteIds(prev => {
      const exists = prev.includes(id)
      const next = exists ? prev.filter(x => x !== id) : [...prev, id]
      try { localStorage.setItem('adcraft_fav_copies', JSON.stringify(next)) } catch {}
      showToast(exists ? 'Removed from favorites' : 'Saved to favorites!')
      return next
    })
  }

  const showToast = (msg: string) => {
    setToastMsg(msg)
    window.setTimeout(() => setToastMsg(null), 2500)
  }

  const handleCopyClipboard = (text: string) => {
    navigator.clipboard?.writeText(text)
    showToast('Copied text to clipboard!')
  }

  const handleRegenerateAll = async (overrideTone?: string) => {
    setRegenerating(true)
    const activeTone = overrideTone || toneFilter
    try {
      const regenerated = await generateAdCopies({
        product_name: product.product_name,
        product_description: product.product_description,
        product_features: product.product_features,
        brand: product.brand || brandKit?.brand_name || '',
        price: product.price,
        target_audience: product.target_audience,
        brand_tone: activeTone,
        language: settings?.default_language || 'English (US)',
        call_to_action: brandKit?.default_cta || 'Shop Now'
      })
      setCopies(regenerated)
      showToast(`Regenerated 10 variations (${activeTone})!`)
    } finally {
      setRegenerating(false)
    }
  }

  const handleRegenerateSingle = (id: number) => {
    const card = copies.find(c => c.id === id)
    if (!card) return
    const f0 = product.product_features[0] || 'everyday quality'
    const variants = [
      { headline: `${product.product_name}: Re-imagined.`, body: `Discover next-level performance engineered with ${f0}.` },
      { headline: `Why everyone loves ${product.product_name}.`, body: `Built for modern routines — experience ${f0}${product.price ? ` for ${product.price}` : ''}.` },
      { headline: `Ready to upgrade?`, body: `Switch to ${product.product_name} today and feel the difference of ${f0}.` }
    ]
    const nextIdx = variants.findIndex(v => v.headline === card.headline)
    const chosen = variants[(nextIdx + 1) % variants.length]
    const updated = copies.map(c => (c.id === id ? { ...c, ...chosen } : c))
    setCopies(updated)
    showToast(`Refreshed variation #${id}`)
  }

  const filteredCopies = useMemo(() => {
    return copies.filter(c => {
      const matchSearch = search ? (c.headline.toLowerCase().includes(search.toLowerCase()) || c.body.toLowerCase().includes(search.toLowerCase())) : true
      if (!matchSearch) return false
      if (filter === 'All angles') return true
      if (filter === 'Favorites') return favoriteIds.includes(c.id)
      if (filter === 'Emotional') return c.angle.toLowerCase().includes('emotional')
      if (filter === 'Benefits') return c.angle.toLowerCase().includes('benefit') || c.angle.toLowerCase().includes('problem')
      if (filter === 'Direct') return c.angle.toLowerCase().includes('direct') || c.angle.toLowerCase().includes('promo')
      return true
    })
  }, [copies, search, filter, favoriteIds])

  const selectedCopy = copies[selectedCopyIndex] || copies[0] || defaultCopies[0]

  const handleProceedToStudio = async () => {
    setScreen('studio')
    triggerBannerGeneration()
  }

  const primaryImg = selectedImage || (product.product_images && product.product_images.length > 0 ? product.product_images[0] : productImage)

  return <div className="page copies-page">
    <ProgressSteps step={3}/>
    <div className="copy-head">
      <div>
        <Badge tone="purple"><Icon name="sparkles" size={13}/> {copies.length} variations ready</Badge>
        <h1>Choose your strongest angle</h1>
        <p>Each concept is tailored to {product.product_name} and your campaign settings.</p>
      </div>
      <div className="copy-actions">
        <Button variant="secondary" icon="refresh" onClick={() => handleRegenerateAll()} disabled={regenerating}>
          {regenerating ? 'Regenerating...' : 'Regenerate all'}
        </Button>
        <Button onClick={handleProceedToStudio}>Create Banner <Icon name="arrow"/></Button>
      </div>
    </div>

    <div className="filter-row">
      <div className="search-control">
        <Icon name="search"/>
        <input placeholder="Search variations..." value={search} onChange={e => setSearch(e.target.value)}/>
      </div>
      <div className="chips">
        {['All angles','Favorites','Emotional','Benefits','Direct'].map(x => (
          <button key={x} className={filter === x ? 'active' : ''} onClick={() => setFilter(x)}>
            {x}{x === 'Favorites' && favoriteIds.length > 0 ? ` (${favoriteIds.length})` : ''}
          </button>
        ))}
      </div>
      <select
        value={toneFilter}
        onChange={e => {
          setToneFilter(e.target.value)
          handleRegenerateAll(e.target.value)
        }}
      >
        <option>Confident & modern</option>
        <option>Playful & energetic</option>
        <option>Premium & refined</option>
      </select>
    </div>

    <div className="copy-layout">
      <div className="copy-grid">
        {filteredCopies.map((c, i) => {
          const originalIdx = copies.findIndex(orig => orig.id === c.id)
          const isSelected = originalIdx === selectedCopyIndex
          const isEditing = editingCardId === c.id

          return (
            <article
              className={`copy-card ${isSelected ? 'selected' : ''}`}
              key={c.id}
              onClick={() => setSelectedCopyIndex(originalIdx >= 0 ? originalIdx : i)}
            >
              <div className="copy-card-head">
                <Badge tone={i === 0 ? 'purple' : 'neutral'}>{String(i + 1).padStart(2, '0')} · {c.angle}</Badge>
                <span>
                  {isSelected && <Badge tone="green"><Icon name="check" size={12}/> Selected</Badge>}
                  <button
                    onClick={e => { e.stopPropagation(); toggleFavorite(c.id) }}
                    title={favoriteIds.includes(c.id) ? 'Remove from favorites' : 'Save to favorites'}
                    style={{ color: favoriteIds.includes(c.id) ? '#ef4444' : undefined }}
                  >
                    <Icon name="heart" size={16}/>
                  </button>
                  <button onClick={e => { e.stopPropagation(); setEditingCardId(isEditing ? null : c.id) }}><Icon name="edit" size={16}/></button>
                </span>
              </div>

              {isEditing ? (
                <div onClick={e => e.stopPropagation()} style={{ display: 'grid', gap: '6px', margin: '8px 0' }}>
                  <input
                    value={c.headline}
                    onChange={e => {
                      const updated = copies.map(item => item.id === c.id ? { ...item, headline: e.target.value } : item)
                      setCopies(updated)
                    }}
                    style={{ fontWeight: 700, padding: '4px 6px', border: '1px solid var(--primary)', borderRadius: '6px' }}
                  />
                  <textarea
                    value={c.body}
                    onChange={e => {
                      const updated = copies.map(item => item.id === c.id ? { ...item, body: e.target.value } : item)
                      setCopies(updated)
                    }}
                    rows={2}
                    style={{ fontSize: '12px', padding: '4px 6px', border: '1px solid var(--line)', borderRadius: '6px' }}
                  />
                  <input
                    value={c.cta || ''}
                    placeholder="Call to action (e.g. Shop Now)"
                    onChange={e => {
                      const updated = copies.map(item => item.id === c.id ? { ...item, cta: e.target.value } : item)
                      setCopies(updated)
                    }}
                    style={{ fontSize: '12px', padding: '4px 6px', border: '1px solid var(--line)', borderRadius: '6px' }}
                  />
                  <Button variant="secondary" onClick={() => setEditingCardId(null)}>Save Copy</Button>
                </div>
              ) : (
                <>
                  <h3>{c.headline}</h3>
                  <p>{c.body}</p>
                  <small>{c.supporting_text || 'Designed for maximum conversion'}</small>
                </>
              )}

              <div className="copy-card-foot">
                <Badge tone="neutral">{c.cta || 'Shop Now'}</Badge>
                <span>
                  <button title="Copy text" onClick={e => { e.stopPropagation(); handleCopyClipboard(`${c.headline}\n${c.body}`) }}>
                    <Icon name="copy" size={16}/>
                  </button>
                  <button title="Edit" onClick={e => { e.stopPropagation(); setEditingCardId(isEditing ? null : c.id) }}>
                    <Icon name="edit" size={16}/>
                  </button>
                  <button title="Regenerate single" onClick={e => { e.stopPropagation(); handleRegenerateSingle(c.id) }}>
                    <Icon name="refresh" size={16}/>
                  </button>
                </span>
              </div>
            </article>
          )
        })}
      </div>

      <aside className="selected-summary">
        <span className="eyebrow">SELECTED CONCEPT</span>
        <h2>{selectedCopy.headline}</h2>
        <p>{selectedCopy.body}</p>
        <div className="summary-product">
          <img src={primaryImg} alt=""/>
          <span><b>{product.product_name}</b><small>{selectedCopy.angle}</small></span>
        </div>
        <Button className="full-btn" onClick={handleProceedToStudio}>Create Banner <Icon name="arrow"/></Button>
        <button className="text-btn" onClick={() => setEditingCardId(selectedCopy.id)}>
          <Icon name="edit" size={15}/> Edit selected copy
        </button>
      </aside>
    </div>

    {toastMsg && (
      <div className="toast" style={{ position: 'fixed', bottom: '24px', right: '24px', zIndex: 100 }}>
        <span><Icon name="check"/></span>
        <div><b>Success</b><p>{toastMsg}</p></div>
      </div>
    )}
  </div>
}

function Studio({
  setScreen,
  campaign,
  onProjectSaved
}: {
  setScreen: (s: Screen) => void
  campaign: CampaignContextProps
  onProjectSaved: () => void
}) {
  const {
    product,
    setProduct,
    selectedImage,
    setSelectedImage,
    copies,
    setCopies,
    selectedCopyIndex,
    setSelectedCopyIndex,
    templateId,
    setTemplateId,
    format,
    setFormat,
    bannerResult,
    bannerLoading,
    bannerError,
    triggerBannerGeneration,
    currentProjectId,
    setCurrentProjectId,
    currentProjectName,
    setCurrentProjectName,
    hiddenLayers,
    setHiddenLayers,
    customColors,
    setCustomColors,
    brandKit
  } = campaign

  const [leftTab, setLeftTab] = useState('Templates')
  const [exportOpen, setExportOpen] = useState(false)
  const [exportFormat, setExportFormat] = useState<'PNG' | 'JPG'>('PNG')
  const [exportQuality, setExportQuality] = useState<number>(92)
  const [exported, setExported] = useState(false)
  const [saving, setSaving] = useState(false)
  const [toastMsg, setToastMsg] = useState<string | null>(null)
  const [templates, setTemplates] = useState<TemplateData[]>([])
  const [templateSearch, setTemplateSearch] = useState('')
  const [templateCategory, setTemplateCategory] = useState('All')
  const [zoom, setZoom] = useState(1.0)

  const selectedCopy = copies[selectedCopyIndex] || copies[0] || defaultCopies[0]
  const [headlineText, setHeadlineText] = useState(selectedCopy.headline)
  const [ctaText, setCtaText] = useState(selectedCopy.cta || 'Shop Now')

  // History stack for Undo / Redo (seeded with initial state)
  const [history, setHistory] = useState<Array<{
    templateId: string
    format: string
    headline: string
    cta: string
    hiddenLayers: string[]
    selectedImage: string
    customColors: string[]
  }>>([{
    templateId,
    format,
    headline: selectedCopy.headline,
    cta: selectedCopy.cta || 'Shop Now',
    hiddenLayers,
    selectedImage,
    customColors
  }])
  const [historyIndex, setHistoryIndex] = useState(0)

  useEffect(() => {
    setHeadlineText(selectedCopy.headline)
    setCtaText(selectedCopy.cta || 'Shop Now')
  }, [selectedCopy])

  useEffect(() => {
    getTemplates().then(setTemplates)
  }, [])

  const showToast = (msg: string) => {
    setToastMsg(msg)
    window.setTimeout(() => setToastMsg(null), 3000)
  }

  // Push state to history stack
  const pushHistory = (state: {
    templateId: string
    format: string
    headline: string
    cta: string
    hiddenLayers: string[]
    selectedImage: string
    customColors?: string[]
  }) => {
    const entry = { ...state, customColors: state.customColors ?? customColors }
    setHistory(prev => [...prev.slice(0, historyIndex + 1), entry])
    setHistoryIndex(prev => prev + 1)
  }

  // Handle Undo
  const handleUndo = () => {
    if (historyIndex > 0) {
      const targetState = history[historyIndex - 1]
      setHistoryIndex(prev => prev - 1)
      setTemplateId(targetState.templateId)
      setFormat(targetState.format)
      setHeadlineText(targetState.headline)
      setCtaText(targetState.cta)
      setHiddenLayers(targetState.hiddenLayers)
      setSelectedImage(targetState.selectedImage)
      setCustomColors(targetState.customColors || [])
      triggerBannerGeneration({
        template_id: targetState.templateId,
        format: targetState.format,
        headline: targetState.headline,
        cta: targetState.cta,
        hidden_layers: targetState.hiddenLayers,
        image: targetState.selectedImage,
        custom_colors: targetState.customColors || []
      })
      showToast('Undo applied')
    }
  }

  // Handle Redo
  const handleRedo = () => {
    if (historyIndex < history.length - 1) {
      const targetState = history[historyIndex + 1]
      setHistoryIndex(prev => prev + 1)
      setTemplateId(targetState.templateId)
      setFormat(targetState.format)
      setHeadlineText(targetState.headline)
      setCtaText(targetState.cta)
      setHiddenLayers(targetState.hiddenLayers)
      setSelectedImage(targetState.selectedImage)
      setCustomColors(targetState.customColors || [])
      triggerBannerGeneration({
        template_id: targetState.templateId,
        format: targetState.format,
        headline: targetState.headline,
        cta: targetState.cta,
        hidden_layers: targetState.hiddenLayers,
        image: targetState.selectedImage,
        custom_colors: targetState.customColors || []
      })
      showToast('Redo applied')
    }
  }

  // 1. Template selection handler — immediately triggers backend re-render
  const handleSelectTemplate = (tId: string) => {
    setTemplateId(tId)
    pushHistory({
      templateId: tId,
      format,
      headline: headlineText,
      cta: ctaText,
      hiddenLayers,
      selectedImage
    })
    triggerBannerGeneration({ template_id: tId })
    showToast(`Template changed to ${tId}`)
  }

  // 2. Format selection handler — immediately triggers backend re-render
  const handleSelectFormat = (newFmt: string) => {
    setFormat(newFmt)
    pushHistory({
      templateId,
      format: newFmt,
      headline: headlineText,
      cta: ctaText,
      hiddenLayers,
      selectedImage
    })
    triggerBannerGeneration({ format: newFmt })
    showToast(`Format changed to ${newFmt}`)
  }

  // 3. Layer visibility toggle — immediately updates layer and re-renders
  const toggleLayer = (layerKey: string) => {
    const isCurrentlyHidden = hiddenLayers.includes(layerKey)
    const nextHidden = isCurrentlyHidden
      ? hiddenLayers.filter(l => l !== layerKey)
      : [...hiddenLayers, layerKey]
    
    setHiddenLayers(nextHidden)
    pushHistory({
      templateId,
      format,
      headline: headlineText,
      cta: ctaText,
      hiddenLayers: nextHidden,
      selectedImage
    })
    triggerBannerGeneration({ hidden_layers: nextHidden })
    showToast(isCurrentlyHidden ? `Shown layer: ${layerKey}` : `Hidden layer: ${layerKey}`)
  }

  // 4. Headline / CTA Apply (persists into active copy variation + undo history)
  const handleApplyHeadline = () => {
    if (headlineText.trim()) {
      const updated = copies.map((c, idx) => idx === selectedCopyIndex ? { ...c, headline: headlineText.trim() } : c)
      setCopies(updated)
      pushHistory({
        templateId,
        format,
        headline: headlineText.trim(),
        cta: ctaText,
        hiddenLayers,
        selectedImage
      })
      triggerBannerGeneration({ headline: headlineText.trim() })
      showToast('Headline updated!')
    }
  }

  const handleApplyCta = () => {
    if (ctaText.trim()) {
      const updated = copies.map((c, idx) => idx === selectedCopyIndex ? { ...c, cta: ctaText.trim() } : c)
      setCopies(updated)
      pushHistory({
        templateId,
        format,
        headline: headlineText,
        cta: ctaText.trim(),
        hiddenLayers,
        selectedImage
      })
      triggerBannerGeneration({ cta: ctaText.trim() })
      showToast('Call to Action updated!')
    }
  }

  // 5. Image selection from Assets
  const handleSelectImage = (imgUrl: string) => {
    setSelectedImage(imgUrl)
    pushHistory({
      templateId,
      format,
      headline: headlineText,
      cta: ctaText,
      hiddenLayers,
      selectedImage: imgUrl
    })
    triggerBannerGeneration({ image: imgUrl })
    showToast('Product hero image updated')
  }

  // 6. Generate fresh variation (cycles to next AI copy angle)
  const handleGenerateVariation = () => {
    if (copies.length > 1) {
      const nextIdx = (selectedCopyIndex + 1) % copies.length
      const nextCopy = copies[nextIdx]
      setSelectedCopyIndex(nextIdx)
      setHeadlineText(nextCopy.headline)
      setCtaText(nextCopy.cta || 'Shop Now')
      pushHistory({
        templateId,
        format,
        headline: nextCopy.headline,
        cta: nextCopy.cta || 'Shop Now',
        hiddenLayers,
        selectedImage
      })
      triggerBannerGeneration({ headline: nextCopy.headline, cta: nextCopy.cta || 'Shop Now', body: nextCopy.body })
      showToast(`Variation: ${nextCopy.angle}`)
    } else {
      triggerBannerGeneration()
      showToast('Regenerated banner!')
    }
  }

  // Save Project to SQLite backend
  const handleSaveProject = async () => {
    setSaving(true)
    try {
      const payload: Partial<ProjectData> = {
        name: currentProjectName || `${product.product_name} Campaign`,
        product_url: product.product_url,
        product_name: product.product_name,
        brand: product.brand,
        price: product.price,
        product_description: product.product_description,
        product_features: product.product_features,
        product_images: product.product_images,
        selected_image: selectedImage,
        target_audience: product.target_audience,
        generated_copies: copies,
        selected_copy_index: selectedCopyIndex,
        selected_template_id: templateId,
        selected_format: format,
        banner_id: bannerResult?.banner_id || '',
        banner_url: bannerResult?.image_url || '',
        banner_base64: bannerResult?.image_base64 || '',
        status: 'Ready'
      }

      if (currentProjectId) {
        await updateProject(currentProjectId, payload)
      } else {
        const created = await saveProject(payload)
        setCurrentProjectId(created.id)
      }
      showToast('Project saved successfully!')
      onProjectSaved()
    } catch (err: any) {
      showToast(`Error: ${err.message || 'Failed to save project'}`)
    } finally {
      setSaving(false)
    }
  }

  const doExport = async () => {
    const ext = exportFormat === 'JPG' ? 'jpg' : 'png'
    const baseFilename = `${(product.product_name || 'adcraft-banner').replace(/[^a-zA-Z0-9]+/g, '-').replace(/^-|-$/g, '').toLowerCase()}-${templateId}-${format}.${ext}`

    if (bannerResult?.banner_id) {
      await recordDownload(bannerResult.banner_id, currentProjectId || undefined, exportFormat, exportQuality)
    }

    if (bannerResult?.image_base64) {
      if (exportFormat === 'JPG') {
        await new Promise<void>((resolve) => {
          const img = new Image()
          img.onload = () => {
            const canvas = document.createElement('canvas')
            canvas.width = img.naturalWidth || 1080
            canvas.height = img.naturalHeight || 1080
            const ctx = canvas.getContext('2d')
            if (ctx) {
              ctx.fillStyle = '#ffffff'
              ctx.fillRect(0, 0, canvas.width, canvas.height)
              ctx.drawImage(img, 0, 0)
              const jpgData = canvas.toDataURL('image/jpeg', exportQuality / 100)
              const link = document.createElement('a')
              link.href = jpgData
              link.download = baseFilename
              link.click()
            }
            resolve()
          }
          img.onerror = () => resolve()
          img.src = bannerResult.image_base64!
        })
      } else {
        const link = document.createElement('a')
        link.href = bannerResult.image_base64
        link.download = baseFilename
        link.click()
      }
    } else if (bannerResult?.banner_id) {
      const url = getBannerDownloadUrl(bannerResult.banner_id, currentProjectId || undefined, exportFormat, exportQuality)
      const link = document.createElement('a')
      link.href = url
      link.download = baseFilename
      link.click()
    } else if (bannerResult?.image_url) {
      const link = document.createElement('a')
      link.href = bannerResult.image_url
      link.download = baseFilename
      link.target = '_blank'
      link.click()
    }
    setExported(true)
    setExportOpen(false)
    showToast(`Exported ${exportFormat} (${baseFilename})!`)
    onProjectSaved()
    window.setTimeout(() => setExported(false), 3000)
  }

  // Trigger banner generation initially if needed
  useEffect(() => {
    if (!bannerResult && !bannerLoading) {
      triggerBannerGeneration()
    }
  }, [])

  // Filter templates
  const filteredTemplates = templates.filter(t => {
    const matchQuery = !templateSearch.trim() ||
      t.name.toLowerCase().includes(templateSearch.toLowerCase()) ||
      t.description.toLowerCase().includes(templateSearch.toLowerCase()) ||
      t.category.toLowerCase().includes(templateSearch.toLowerCase())
    const matchCategory = templateCategory === 'All' || t.category.toLowerCase().includes(templateCategory.toLowerCase())
    return matchQuery && matchCategory
  })

  // All product images
  const allImages = Array.from(new Set([
    ...(product.product_images || []),
    productImage,
    secondImage
  ])).filter(Boolean)

  // Color swatches for Background tab
  const colorPalettes = [
    { name: 'Navy Modern', hex: '#17213D' },
    { name: 'Flash Coral', hex: '#EB5757' },
    { name: 'Electric Lime', hex: '#F0FF6B' },
    { name: 'Dark Slate', hex: '#0F172A' },
    { name: 'Obsidian Cyan', hex: '#0B0C10' },
    { name: 'Forest Sage', hex: '#1E392A' },
    { name: 'Editorial Cream', hex: '#FAF7F2' },
    { name: 'Brand Primary', hex: brandKit?.colors?.[0] || '#2563EB' }
  ]

  // Calculate canvas aspect ratio
  const getCanvasAspectRatio = (fmt: string) => {
    if (fmt.includes('1080x1920') || fmt.includes('9:16')) return '9 / 16'
    if (fmt.includes('1080x1350') || fmt.includes('4:5')) return '4 / 5'
    if (fmt.includes('1200x630') || fmt.includes('1.91:1')) return '1200 / 630'
    return '1 / 1'
  }

  return <div className="studio-shell">
    <div className="studio-top">
      <div className="studio-brand">
        <button className="icon-btn" onClick={() => setScreen('copies')} title="Back to Copy Generator"><Icon name="arrow"/></button>
        <Logo/><i/>
        <span>
          <input
            value={currentProjectName}
            onChange={e => setCurrentProjectName(e.target.value)}
            style={{ fontWeight: 700, border: 'none', background: 'transparent', outline: 'none', color: 'var(--ink)' }}
          />
          <small>
            Pillow (PIL) Template Engine · {templateId} · {format}
          </small>
        </span>
      </div>
      <div className="history">
        <button title="Undo" onClick={handleUndo} disabled={historyIndex <= 0} style={{ opacity: historyIndex <= 0 ? 0.4 : 1 }}><Icon name="undo"/></button>
        <button title="Redo" onClick={handleRedo} disabled={historyIndex >= history.length - 1} style={{ opacity: historyIndex >= history.length - 1 ? 0.4 : 1 }}><Icon name="redo"/></button>
      </div>
      <div className="studio-actions">
        {bannerLoading ? (
          <Badge tone="purple"><span className="spinner"/> Generating...</Badge>
        ) : bannerError ? (
          <Badge tone="orange">Failed</Badge>
        ) : (
          <Badge tone="green"><Icon name="check" size={13}/> Ready</Badge>
        )}
        <Button variant="secondary" icon="save" onClick={handleSaveProject} disabled={saving}>
          {saving ? 'Saving...' : 'Save Project'}
        </Button>
        <Button variant="secondary" icon="sparkles" onClick={handleGenerateVariation} disabled={bannerLoading}>
          {bannerLoading ? 'Rendering...' : 'Generate variation'}
        </Button>
        <Button icon="download" onClick={() => setExportOpen(true)}>Export</Button>
      </div>
    </div>

    <div className="studio-body">
      {/* 1. Tool Rail */}
      <aside className="tool-rail">
        {[
          ['Templates', 'layout'],
          ['Assets', 'image'],
          ['Background', 'palette'],
          ['Text', 'type'],
          ['Elements', 'shapes']
        ].map(([label, icon]) => (
          <button
            key={label}
            className={leftTab === label ? 'active' : ''}
            onClick={() => setLeftTab(label)}
          >
            <Icon name={icon as IconName}/><span>{label}</span>
          </button>
        ))}
      </aside>

      {/* 2. Side Asset Panel */}
      <aside className="asset-panel">
        <div className="asset-title">
          <div><h2>{leftTab}</h2><p>Curated for {product.brand && product.brand.toLowerCase() !== 'no brand' ? product.brand : 'your product'}</p></div>
        </div>

        {/* Tab 1: Templates */}
        {leftTab === 'Templates' && (
          <>
            <div className="asset-search">
              <Icon name="search" size={16}/>
              <input
                placeholder="Search templates..."
                value={templateSearch}
                onChange={e => setTemplateSearch(e.target.value)}
              />
            </div>
            <div className="asset-cats" style={{ display: 'flex', gap: '4px', overflowX: 'auto', paddingBottom: '4px' }}>
              {['All', 'Electronics', 'E-commerce', 'Lifestyle', 'Fashion', 'Food'].map(cat => (
                <button
                  key={cat}
                  className={templateCategory === cat ? 'active' : ''}
                  onClick={() => setTemplateCategory(cat)}
                  style={{ fontSize: '11px', padding: '4px 8px', borderRadius: '4px' }}
                >
                  {cat}
                </button>
              ))}
            </div>
            <div className="template-mini-grid">
              {filteredTemplates.map(t => {
                const bg = t.preview_placeholder_color || '#17213D'
                const hex = bg.replace('#', '')
                const isLight = hex.length === 6 && (
                  0.299 * parseInt(hex.slice(0, 2), 16) +
                  0.587 * parseInt(hex.slice(2, 4), 16) +
                  0.114 * parseInt(hex.slice(4, 6), 16)
                ) / 255 > 0.58
                const fg = isLight ? '#0f172a' : '#ffffff'
                const borderSub = isLight ? '1px solid rgba(15, 23, 42, 0.12)' : 'none'
                return (
                  <button
                    key={t.id}
                    className={`template-mini ${templateId === t.id ? 'active' : ''}`}
                    onClick={() => handleSelectTemplate(t.id)}
                    style={{
                      border: templateId === t.id ? '2px solid var(--primary)' : '1px solid var(--line)',
                      padding: '6px',
                      borderRadius: '8px',
                      cursor: 'pointer',
                      background: templateId === t.id ? 'rgba(37, 99, 235, 0.06)' : 'var(--surface)',
                      aspectRatio: 'auto',
                      height: 'auto',
                      textAlign: 'left'
                    }}
                  >
                    <div
                      style={{
                        position: 'static',
                        background: bg,
                        border: borderSub,
                        borderRadius: '6px',
                        padding: '10px 8px',
                        color: fg,
                        display: 'grid',
                        gap: '4px',
                        minHeight: '78px',
                        alignContent: 'space-between'
                      }}
                    >
                      <small style={{ fontSize: '9px', opacity: 0.78, letterSpacing: '0.06em', lineHeight: 1.2 }}>{t.category.toUpperCase()}</small>
                      <b style={{ display: 'block', fontSize: '12px', lineHeight: 1.2, color: fg }}>{t.name}</b>
                      <span
                        style={{
                          fontSize: '9px',
                          fontWeight: 600,
                          opacity: 0.9,
                          whiteSpace: 'nowrap',
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                          background: isLight ? 'rgba(15, 23, 42, 0.08)' : 'rgba(255, 255, 255, 0.16)',
                          color: fg,
                          padding: '2px 6px',
                          borderRadius: '999px',
                          width: 'fit-content',
                          maxWidth: '100%'
                        }}
                      >
                        {t.ratios[0]}
                      </span>
                    </div>
                  </button>
                )
              })}
            </div>
            <div style={{ padding: '12px 8px 0', fontSize: '11px', color: 'var(--muted)' }}>
              <p>💡 Click any template above to instantly re-render with the backend banner engine.</p>
            </div>
          </>
        )}

        {/* Tab 2: Assets */}
        {leftTab === 'Assets' && (
          <div style={{ display: 'grid', gap: '12px' }}>
            <p style={{ fontSize: '12px', color: 'var(--muted)' }}>Select product image to use on the banner creative:</p>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '8px' }}>
              {allImages.map((imgUrl, idx) => {
                const isSelected = selectedImage === imgUrl
                return (
                  <div
                    key={idx}
                    onClick={() => handleSelectImage(imgUrl)}
                    style={{
                      border: isSelected ? '2px solid var(--primary)' : '1px solid var(--line)',
                      borderRadius: '8px',
                      overflow: 'hidden',
                      position: 'relative',
                      cursor: 'pointer',
                      aspectRatio: '1',
                      background: '#f1f5f9'
                    }}
                  >
                    <img src={imgUrl} alt="" style={{ width: '100%', height: '100%', objectFit: 'cover' }}/>
                    {isSelected && (
                      <span style={{ position: 'absolute', top: '4px', right: '4px', background: 'var(--primary)', color: '#fff', borderRadius: '50%', width: '18px', height: '18px', display: 'grid', placeItems: 'center', fontSize: '10px' }}>
                        ✓
                      </span>
                    )}
                  </div>
                )
              })}
            </div>
            <div style={{ borderTop: '1px solid var(--line)', paddingTop: '10px' }}>
              <label style={{ fontSize: '12px', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Upload Custom Image</label>
              <input
                type="file"
                accept="image/*"
                onChange={e => {
                  const file = e.target.files?.[0]
                  if (file) {
                    const reader = new FileReader()
                    reader.onload = ev => {
                      if (ev.target?.result) {
                        const dataUrl = ev.target.result as string
                        const updatedImgs = Array.from(new Set([dataUrl, ...(product.product_images || [])]))
                        setProduct({ ...product, product_images: updatedImgs })
                        handleSelectImage(dataUrl)
                      }
                    }
                    reader.readAsDataURL(file)
                  }
                }}
                style={{ fontSize: '11px' }}
              />
            </div>
          </div>
        )}

        {/* Tab 3: Background */}
        {leftTab === 'Background' && (
          <div style={{ display: 'grid', gap: '14px' }}>
            <p style={{ fontSize: '12px', color: 'var(--muted)' }}>Select palette accent for template styling & backlight:</p>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '8px' }}>
              {colorPalettes.map(c => (
                <button
                  key={c.name}
                  onClick={() => {
                    setCustomColors([c.hex])
                    pushHistory({
                      templateId,
                      format,
                      headline: headlineText,
                      cta: ctaText,
                      hiddenLayers,
                      selectedImage,
                      customColors: [c.hex]
                    })
                    triggerBannerGeneration({ custom_colors: [c.hex] })
                    showToast(`Applied ${c.name} background palette`)
                  }}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    padding: '8px',
                    border: customColors.length === 1 && customColors[0] === c.hex ? '2px solid var(--primary)' : '1px solid var(--line)',
                    borderRadius: '8px',
                    background: 'var(--surface)',
                    cursor: 'pointer'
                  }}
                >
                  <span style={{ width: '20px', height: '20px', borderRadius: '50%', background: c.hex, border: '1px solid rgba(0,0,0,0.1)' }}/>
                  <span style={{ fontSize: '11px', fontWeight: 500 }}>{c.name}</span>
                </button>
              ))}
            </div>
            <div style={{ borderTop: '1px solid var(--line)', paddingTop: '10px', display: 'grid', gap: '8px' }}>
              {brandKit && brandKit.colors.length > 0 && (
                <button
                  className="btn btn-secondary"
                  style={{ width: '100%', fontSize: '12px', justifyContent: 'space-between' }}
                  onClick={() => {
                    setCustomColors(brandKit.colors)
                    pushHistory({
                      templateId,
                      format,
                      headline: headlineText,
                      cta: ctaText,
                      hiddenLayers,
                      selectedImage,
                      customColors: brandKit.colors
                    })
                    triggerBannerGeneration({ custom_colors: brandKit.colors })
                    showToast('Applied full Brand Kit palette!')
                  }}
                >
                  <span>Apply Brand Kit Palette</span>
                  <span style={{ display: 'flex', gap: '2px' }}>
                    {brandKit.colors.slice(0, 3).map((hex, i) => (
                      <i key={i} style={{ width: '10px', height: '10px', borderRadius: '50%', background: hex, display: 'inline-block', border: '1px solid rgba(0,0,0,0.15)' }}/>
                    ))}
                  </span>
                </button>
              )}
              <button
                className="btn btn-secondary"
                style={{ width: '100%', fontSize: '12px' }}
                onClick={() => {
                  setCustomColors([])
                  pushHistory({
                    templateId,
                    format,
                    headline: headlineText,
                    cta: ctaText,
                    hiddenLayers,
                    selectedImage,
                    customColors: []
                  })
                  triggerBannerGeneration({ custom_colors: [] })
                  showToast('Reset to template default colors')
                }}
              >
                Reset to Template Default
              </button>
              <button
                className={`btn btn-${hiddenLayers.includes('background') ? 'secondary' : 'primary'}`}
                style={{ width: '100%', fontSize: '12px' }}
                onClick={() => toggleLayer('background')}
              >
                {hiddenLayers.includes('background') ? 'Show Background Glow' : 'Hide Background Glow'}
              </button>
            </div>
          </div>
        )}

        {/* Tab 4: Text */}
        {leftTab === 'Text' && (
          <div style={{ display: 'grid', gap: '10px' }}>
            <p style={{ fontSize: '12px', color: 'var(--muted)' }}>Select an AI advertising angle to apply:</p>
            <div style={{ display: 'grid', gap: '8px', maxHeight: '450px', overflowY: 'auto' }}>
              {copies.map((c, idx) => {
                const isSelected = selectedCopyIndex === idx
                return (
                  <div
                    key={c.id || idx}
                    onClick={() => {
                      setSelectedCopyIndex(idx)
                      setHeadlineText(c.headline)
                      setCtaText(c.cta || 'Shop Now')
                      triggerBannerGeneration({ headline: c.headline, cta: c.cta, body: c.body })
                      showToast(`Applied ${c.angle} copy`)
                    }}
                    style={{
                      border: isSelected ? '2px solid var(--primary)' : '1px solid var(--line)',
                      borderRadius: '8px',
                      padding: '8px 10px',
                      cursor: 'pointer',
                      background: isSelected ? 'rgba(37, 99, 235, 0.05)' : 'var(--surface)'
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                      <Badge tone="purple">{c.angle}</Badge>
                      {isSelected && <span style={{ color: 'var(--primary)', fontSize: '12px', fontWeight: 700 }}>Active</span>}
                    </div>
                    <b style={{ fontSize: '11px', display: 'block', color: 'var(--ink)' }}>{c.headline}</b>
                    <p style={{ fontSize: '10px', color: 'var(--muted)', margin: '4px 0 0' }}>{c.body}</p>
                  </div>
                )
              })}
            </div>
          </div>
        )}

        {/* Tab 5: Elements */}
        {leftTab === 'Elements' && (
          <div style={{ display: 'grid', gap: '12px' }}>
            <p style={{ fontSize: '12px', color: 'var(--muted)' }}>Toggle creative design components:</p>
            <div style={{ display: 'grid', gap: '8px' }}>
              <button
                className="btn btn-secondary"
                style={{ width: '100%', justifyContent: 'space-between', fontSize: '12px' }}
                onClick={() => toggleLayer('cta')}
              >
                <span>Call to Action Button</span>
                <span>{hiddenLayers.includes('cta') ? 'Hidden ✕' : 'Visible ✓'}</span>
              </button>
              <button
                className="btn btn-secondary"
                style={{ width: '100%', justifyContent: 'space-between', fontSize: '12px' }}
                onClick={() => toggleLayer('product_image')}
              >
                <span>Product Image Layer</span>
                <span>{hiddenLayers.includes('product_image') ? 'Hidden ✕' : 'Visible ✓'}</span>
              </button>
              <button
                className="btn btn-secondary"
                style={{ width: '100%', justifyContent: 'space-between', fontSize: '12px' }}
                onClick={() => toggleLayer('headline')}
              >
                <span>Headline Text Layer</span>
                <span>{hiddenLayers.includes('headline') ? 'Hidden ✕' : 'Visible ✓'}</span>
              </button>
              <button
                className="btn btn-secondary"
                style={{ width: '100%', justifyContent: 'space-between', fontSize: '12px' }}
                onClick={() => toggleLayer('brand')}
              >
                <span>Brand / Logo Layer</span>
                <span>{hiddenLayers.includes('brand') ? 'Hidden ✕' : 'Visible ✓'}</span>
              </button>
              <button
                className="btn btn-secondary"
                style={{ width: '100%', justifyContent: 'space-between', fontSize: '12px' }}
                onClick={() => toggleLayer('background')}
              >
                <span>Ambient Backlight Aura</span>
                <span>{hiddenLayers.includes('background') ? 'Hidden ✕' : 'Visible ✓'}</span>
              </button>
            </div>
          </div>
        )}
      </aside>

      {/* 3. Main Canvas Viewport */}
      <main className="canvas-area">
        <div className="canvas-toolbar">
          <div>
            <select value={format} onChange={e => handleSelectFormat(e.target.value)}>
              <option value="1080x1080">Instagram 1:1 (1080 × 1080)</option>
              <option value="1080x1920">Story / Reels 9:16 (1080 × 1920)</option>
              <option value="1080x1350">Instagram Portrait 4:5 (1080 × 1350)</option>
              <option value="1200x630">Facebook Feed 1.91:1 (1200 × 630)</option>
            </select>
            <button onClick={() => setZoom(1.0)}><Icon name="grid" size={16}/> {Math.round(zoom * 100)}%</button>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            {bannerError && (
              <span style={{ fontSize: '12px', color: 'var(--danger)' }}>
                {bannerError} <button onClick={() => triggerBannerGeneration()} style={{ textDecoration: 'underline' }}>Retry</button>
              </span>
            )}
            <button onClick={() => { setZoom(1.0); showToast("Canvas centered at 100%") }}><Icon name="layers" size={16}/> Position</button>
            <button onClick={() => triggerBannerGeneration()} title="Re-render banner"><Icon name="refresh" size={16}/></button>
          </div>
        </div>

        <div className="canvas-stage">
          <div
            style={{
              aspectRatio: getCanvasAspectRatio(format),
              width: '100%',
              maxWidth: format.includes('1200x630') || format.includes('1.91:1')
                ? '560px'
                : format.includes('1080x1920') || format.includes('9:16')
                ? '280px'
                : format.includes('1080x1350') || format.includes('4:5')
                ? '340px'
                : '420px',
              maxHeight: '520px',
              transform: `scale(${zoom})`,
              transformOrigin: 'center center',
              transition: 'transform 0.15s ease',
              position: 'relative',
              borderRadius: '12px',
              overflow: 'hidden',
              boxShadow: '0 20px 45px -10px rgba(0, 0, 0, 0.35)',
              background: '#0f172a',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}
          >
            {/* Loading Overlay */}
            {bannerLoading && (
              <div
                style={{
                  position: 'absolute',
                  inset: 0,
                  background: 'rgba(15, 23, 42, 0.65)',
                  backdropFilter: 'blur(3px)',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '8px',
                  zIndex: 10,
                  color: '#fff',
                  fontSize: '13px',
                  fontWeight: 600
                }}
              >
                <span className="spinner" style={{ width: '24px', height: '24px' }}/>
                <span>Rendering template...</span>
              </div>
            )}

            {/* Generated Image or Live Fallback */}
            {bannerResult?.image_base64 ? (
              <img
                src={bannerResult.image_base64}
                alt="AI Generated Social Media Ad Banner"
                style={{ width: '100%', height: '100%', objectFit: 'contain', display: 'block' }}
              />
            ) : (
              <div className="ad-canvas portrait" style={{ width: '100%', height: '100%' }}>
                <div className="ad-noise"/>
                <div className="ad-copy">
                  {product.brand && product.brand.toLowerCase() !== 'no brand' ? <small>{product.brand}</small> : null}
                  <h2>{headlineText}</h2>
                  <p>{selectedCopy.body}</p>
                  <button>{ctaText} <Icon name="arrow" size={14}/></button>
                </div>
                <div className="product-orbit">
                  <i/>
                  <img src={selectedImage || productImage} alt={product.product_name}/>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Zoom Controls */}
        <div className="zoom-bar">
          <button onClick={() => setZoom(z => Math.max(0.5, Number((z - 0.15).toFixed(2))))} title="Zoom Out">−</button>
          <span>{Math.round(zoom * 100)}%</span>
          <button onClick={() => setZoom(z => Math.min(1.5, Number((z + 0.15).toFixed(2))))} title="Zoom In">+</button>
          <button onClick={() => setZoom(1.0)} title="Fit to Viewport"><Icon name="layout" size={15}/></button>
        </div>
      </main>

      {/* 4. Properties Sidebar */}
      <aside className="properties">
        <div className="properties-title">
          <h2>Properties</h2>
        </div>

        {/* Banner Engine Info */}
        <div className="prop-section">
          <div className="prop-head"><b>Banner Engine Info</b><Icon name="chevron" size={16}/></div>
          <div style={{ display: 'grid', gap: '6px', fontSize: '12px', color: 'var(--muted)', marginTop: '10px' }}>
            <div><b>Style:</b> <span style={{ color: 'var(--ink)', fontWeight: 600 }}>{templateId}</span></div>
            <div><b>Dimensions:</b> {bannerResult?.dimensions ? `${bannerResult.dimensions.width} × ${bannerResult.dimensions.height}` : format}</div>
            <div><b>Angle:</b> {selectedCopy.angle}</div>
          </div>
        </div>

        {/* Headline Text Section */}
        <div className="prop-section">
          <div className="prop-head" style={{ marginBottom: '6px' }}><b>Headline Text</b><Icon name="chevron" size={16}/></div>
          <textarea
            value={headlineText}
            onChange={e => setHeadlineText(e.target.value)}
            onKeyDown={e => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault()
                handleApplyHeadline()
              }
            }}
            rows={2}
            style={{
              width: '100%',
              fontSize: '12px',
              padding: '8px',
              border: '1px solid var(--line)',
              borderRadius: '6px',
              resize: 'vertical',
              background: 'var(--surface)',
              color: 'var(--ink)',
              fontFamily: 'inherit'
            }}
          />
          <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '6px' }}>
            <button
              onClick={handleApplyHeadline}
              style={{
                fontSize: '11px',
                padding: '4px 10px',
                background: 'var(--primary)',
                color: '#fff',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Update Headline
            </button>
          </div>
        </div>

        {/* Call to Action Section */}
        <div className="prop-section">
          <div className="prop-head" style={{ marginBottom: '6px' }}><b>Call to Action</b><Icon name="chevron" size={16}/></div>
          <input
            value={ctaText}
            onChange={e => setCtaText(e.target.value)}
            onKeyDown={e => {
              if (e.key === 'Enter') {
                e.preventDefault()
                handleApplyCta()
              }
            }}
            style={{
              width: '100%',
              fontSize: '12px',
              padding: '6px 8px',
              border: '1px solid var(--line)',
              borderRadius: '6px',
              background: 'var(--surface)',
              color: 'var(--ink)'
            }}
          />
          <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '6px' }}>
            <button
              onClick={handleApplyCta}
              style={{
                fontSize: '11px',
                padding: '4px 10px',
                background: 'var(--primary)',
                color: '#fff',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Update CTA
            </button>
          </div>
        </div>

        {/* Layers Section */}
        <div className="layers-list">
          <div className="prop-head" style={{ marginBottom: '8px' }}>
            <b>Layers</b>
            <small style={{ fontSize: '10px', color: 'var(--muted)', fontWeight: 400 }}>Click eye to toggle visibility</small>
          </div>
          {[
            ['Headline', 'headline', 'type'],
            ['Product image', 'product_image', 'image'],
            ['CTA button', 'cta', 'shapes'],
            ['Brand / logo', 'brand', 'palette'],
            ['Background', 'background', 'layout']
          ].map(([label, key, icon]) => {
            const isHidden = hiddenLayers.includes(key)
            return (
              <div
                key={key}
                onClick={() => toggleLayer(key)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '8px 10px',
                  borderRadius: '6px',
                  marginBottom: '6px',
                  border: isHidden ? '1px dashed var(--line)' : '1px solid var(--line)',
                  background: isHidden ? 'rgba(0,0,0,0.02)' : 'var(--surface)',
                  cursor: 'pointer',
                  opacity: isHidden ? 0.45 : 1,
                  transition: 'all 0.15s ease'
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Icon name={icon as IconName} size={15}/>
                  <span style={{ fontSize: '12px', fontWeight: 500, textDecoration: isHidden ? 'line-through' : 'none' }}>
                    {label}
                  </span>
                </div>
                <button
                  type="button"
                  title={isHidden ? `Click to show ${label}` : `Click to hide ${label}`}
                  style={{
                    background: 'none',
                    border: 'none',
                    cursor: 'pointer',
                    color: isHidden ? 'var(--muted)' : 'var(--primary)',
                    display: 'grid',
                    placeItems: 'center'
                  }}
                >
                  <Icon name={isHidden ? 'x' : 'eye'} size={15}/>
                </button>
              </div>
            )
          })}
        </div>
      </aside>
    </div>

    {/* Export Modal */}
    {exportOpen && (
      <div className="modal-backdrop">
        <div className="export-modal">
          <div className="modal-head">
            <div>
              <span className="modal-icon"><Icon name="download"/></span>
              <h2>Export your creative</h2>
              <p>Download production-ready banner asset generated for social media.</p>
            </div>
            <button className="icon-btn" onClick={() => setExportOpen(false)}><Icon name="x"/></button>
          </div>
          <div className="export-preview">
            <div className="export-thumb">
              <img src={bannerResult?.image_base64 || selectedImage || productImage} alt=""/>
            </div>
            <span>
              <b>{product.product_name}</b>
              <small>{templateId} · {format}</small>
            </span>
            <Badge tone="green">Ready</Badge>
          </div>
          <div className="export-options">
            <label>
              <span>FILE FORMAT</span>
              <div className="segmented">
                <button
                  type="button"
                  className={exportFormat === 'PNG' ? 'active' : ''}
                  onClick={() => setExportFormat('PNG')}
                >
                  PNG
                </button>
                <button
                  type="button"
                  className={exportFormat === 'JPG' ? 'active' : ''}
                  onClick={() => setExportFormat('JPG')}
                >
                  JPG
                </button>
              </div>
            </label>
            <label>
              <span>QUALITY</span>
              <select
                value={exportQuality}
                onChange={e => setExportQuality(Number(e.target.value))}
                disabled={exportFormat === 'PNG'}
              >
                <option value={100}>Maximum (100% lossless)</option>
                <option value={92}>High resolution (92%)</option>
                <option value={80}>Web optimized (80%)</option>
              </select>
            </label>
          </div>
          <div className="modal-foot">
            <Button variant="secondary" onClick={() => setExportOpen(false)}>Cancel</Button>
            <Button icon="download" onClick={doExport}>Download {exportFormat}</Button>
          </div>
        </div>
      </div>
    )}

    {toastMsg && (
      <div className="toast" style={{ position: 'fixed', bottom: '24px', right: '24px', zIndex: 100 }}>
        <span><Icon name="check"/></span>
        <div><b>Studio</b><p>{toastMsg}</p></div>
      </div>
    )}
  </div>
}

function Projects({
  setScreen,
  onOpenProject,
  initialSearch = '',
  onProjectsChanged
}: {
  setScreen: (s: Screen) => void
  onOpenProject: (proj: ProjectData) => void
  initialSearch?: string
  onProjectsChanged?: () => void
}) {
  const [view, setView] = useState('grid')
  const [projectsList, setProjectsList] = useState<ProjectData[]>([])
  const [search, setSearch] = useState(initialSearch)
  const [sort, setSort] = useState('newest')
  const [statusFilter, setStatusFilter] = useState('all')
  const [templateFilter, setTemplateFilter] = useState('all')
  const [selectedIds, setSelectedIds] = useState<string[]>([])
  const [loading, setLoading] = useState(true)
  const [activeMenuId, setActiveMenuId] = useState<string | null>(null)
  const [toastMsg, setToastMsg] = useState<string | null>(null)

  const showToast = (msg: string) => {
    setToastMsg(msg)
    window.setTimeout(() => setToastMsg(null), 2500)
  }

  useEffect(() => {
    setSearch(initialSearch)
  }, [initialSearch])

  useEffect(() => {
    if (!activeMenuId) return
    const closeMenu = () => setActiveMenuId(null)
    document.addEventListener('click', closeMenu)
    return () => document.removeEventListener('click', closeMenu)
  }, [activeMenuId])

  const loadProjects = async () => {
    setLoading(true)
    const projs = await getProjects({ q: search, sort, status: statusFilter, template_id: templateFilter })
    setProjectsList(projs)
    setSelectedIds(prev => prev.filter(id => projs.some(p => p.id === id)))
    setLoading(false)
  }

  useEffect(() => {
    loadProjects()
  }, [search, sort, statusFilter, templateFilter])

  const toggleSelect = (id: string, e: React.MouseEvent | React.ChangeEvent) => {
    e.stopPropagation()
    setSelectedIds(prev => prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id])
  }

  const handleBatchStatus = async (newStatus: string) => {
    if (selectedIds.length === 0) return
    const count = await batchUpdateProjectStatus(selectedIds, newStatus)
    showToast(`Updated ${count} project(s) to ${newStatus}.`)
    setSelectedIds([])
    loadProjects()
    onProjectsChanged?.()
  }

  const handleBatchDelete = async () => {
    if (selectedIds.length === 0) return
    if (!window.confirm(`Delete ${selectedIds.length} selected project(s)?`)) return
    const count = await batchDeleteProjects(selectedIds)
    showToast(`Deleted ${count} project(s).`)
    setSelectedIds([])
    loadProjects()
    onProjectsChanged?.()
  }

  const handleDelete = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation()
    if (window.confirm("Are you sure you want to delete this project?")) {
      await deleteProject(id)
      showToast('Project deleted.')
      loadProjects()
      onProjectsChanged?.()
    }
  }

  const handleDuplicate = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation()
    await duplicateProject(id)
    showToast('Project duplicated!')
    loadProjects()
    onProjectsChanged?.()
  }

  const handleRename = async (proj: ProjectData, e: React.MouseEvent) => {
    e.stopPropagation()
    const newName = window.prompt("Enter new project name:", proj.name)
    if (newName && newName.trim()) {
      await updateProject(proj.id, { name: newName.trim() })
      showToast('Project renamed!')
      loadProjects()
      onProjectsChanged?.()
    }
  }

  return <div className="page">
    <div className="page-title">
      <div><h1>My Projects</h1><p>Manage your ad copy, banners and saved campaigns.</p></div>
      <Button icon="plus" onClick={() => setScreen('create')}>Create project</Button>
    </div>

    <div className="table-tools">
      <div className="search-control">
        <Icon name="search"/>
        <input
          placeholder="Search projects by name, brand, product..."
          value={search}
          onChange={e => setSearch(e.target.value)}
        />
      </div>
      <Button variant="secondary" icon="filter" onClick={loadProjects}>Refresh</Button>
      <select value={statusFilter} onChange={e => setStatusFilter(e.target.value)} aria-label="Filter by status">
        <option value="all">All Statuses</option>
        <option value="Ready">Ready</option>
        <option value="Draft">Draft</option>
      </select>
      <select value={templateFilter} onChange={e => setTemplateFilter(e.target.value)} aria-label="Filter by template">
        <option value="all">All Templates</option>
        <option value="product_focus">Product Focus</option>
        <option value="promotional">Promotional</option>
        <option value="modern_social">Modern Social</option>
        <option value="minimal_chic">Minimalist Chic</option>
        <option value="bold_motion">Bold Movement</option>
        <option value="fresh_gourmet">Fresh Gourmet</option>
      </select>
      <select value={sort} onChange={e => setSort(e.target.value)}>
        <option value="newest">Newest first</option>
        <option value="last_modified">Last modified</option>
      </select>
      <div className="view-toggle">
        <button className={view === 'grid' ? 'active' : ''} onClick={() => setView('grid')}><Icon name="grid"/></button>
        <button className={view === 'list' ? 'active' : ''} onClick={() => setView('list')}><Icon name="list"/></button>
      </div>
    </div>

    {selectedIds.length > 0 && (
      <div style={{
        display: 'flex',
        flexWrap: 'wrap',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: '12px',
        padding: '10px 14px',
        marginBottom: '16px',
        borderRadius: '10px',
        border: '1px solid var(--primary)',
        background: 'rgba(91, 95, 239, 0.06)'
      }}>
        <span style={{ fontSize: '13px', fontWeight: 600 }}>
          {selectedIds.length} project{selectedIds.length > 1 ? 's' : ''} selected
        </span>
        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
          <Button variant="secondary" onClick={() => handleBatchStatus('Ready')}>Mark Ready</Button>
          <Button variant="secondary" onClick={() => handleBatchStatus('Draft')}>Mark Draft</Button>
          <Button variant="secondary" onClick={handleBatchDelete}>Delete Selected</Button>
          <Button variant="secondary" onClick={() => setSelectedIds([])}>Clear</Button>
        </div>
      </div>
    )}

    {loading ? (
      <div style={{ textAlign: 'center', padding: '48px', color: 'var(--muted)' }}>
        <span className="spinner dark"/> Loading projects...
      </div>
    ) : projectsList.length === 0 ? (
      <div style={{ textAlign: 'center', padding: '64px', border: '1px dashed var(--line)', borderRadius: '12px' }}>
        <Icon name="folder" size={36}/>
        <h3 style={{ margin: '12px 0 6px' }}>No projects found</h3>
        <p style={{ color: 'var(--muted)', margin: '0 0 16px' }}>{search ? `No projects matching "${search}"` : "You haven't saved any ad projects yet."}</p>
        <Button icon="plus" onClick={() => setScreen('create')}>Create your first ad</Button>
      </div>
    ) : (
      <div className={`projects-view ${view}`}>
        {projectsList.map((p) => (
          <article
            className="project-card"
            key={p.id}
            onClick={() => onOpenProject(p)}
            style={{ position: 'relative' }}
          >
            <div className="project-cover">
              <input
                type="checkbox"
                checked={selectedIds.includes(p.id)}
                onChange={(e) => toggleSelect(p.id, e)}
                onClick={(e) => e.stopPropagation()}
                aria-label={`Select ${p.name}`}
                style={{
                  position: 'absolute',
                  top: '12px',
                  left: '12px',
                  zIndex: 5,
                  width: '18px',
                  height: '18px',
                  cursor: 'pointer',
                  accentColor: 'var(--primary)'
                }}
              />
              <img
                src={p.banner_base64 || p.banner_url || p.selected_image || p.product_images?.[0] || productImage}
                alt={p.name}
                onError={(e) => {
                  const img = e.currentTarget
                  if (img.src !== productImage) img.src = productImage
                }}
              />
              <Badge tone={p.status === 'Ready' ? 'green' : 'orange'}>{p.status}</Badge>
              <button
                onClick={(e) => {
                  e.stopPropagation()
                  setActiveMenuId(activeMenuId === p.id ? null : p.id)
                }}
              >
                <Icon name="more"/>
              </button>

              {activeMenuId === p.id && (
                <div
                  onClick={e => e.stopPropagation()}
                  style={{
                    position: 'absolute',
                    top: '40px',
                    right: '12px',
                    background: 'var(--surface)',
                    border: '1px solid var(--line)',
                    borderRadius: '8px',
                    boxShadow: 'var(--shadow)',
                    zIndex: 20,
                    padding: '6px',
                    display: 'grid',
                    gap: '4px',
                    minWidth: '140px'
                  }}
                >
                  <button
                    onClick={() => { onOpenProject(p); setActiveMenuId(null) }}
                    style={{ padding: '6px 8px', textAlign: 'left', border: 0, background: 'transparent', cursor: 'pointer', fontSize: '12px' }}
                  >
                    Open in Studio
                  </button>
                  <button
                    onClick={(e) => { handleRename(p, e); setActiveMenuId(null) }}
                    style={{ padding: '6px 8px', textAlign: 'left', border: 0, background: 'transparent', cursor: 'pointer', fontSize: '12px' }}
                  >
                    Rename
                  </button>
                  <button
                    onClick={(e) => { handleDuplicate(p.id, e); setActiveMenuId(null) }}
                    style={{ padding: '6px 8px', textAlign: 'left', border: 0, background: 'transparent', cursor: 'pointer', fontSize: '12px' }}
                  >
                    Duplicate
                  </button>
                  <button
                    onClick={(e) => { handleDelete(p.id, e); setActiveMenuId(null) }}
                    style={{ padding: '6px 8px', textAlign: 'left', border: 0, background: 'transparent', cursor: 'pointer', color: 'var(--danger)', fontSize: '12px' }}
                  >
                    Delete
                  </button>
                </div>
              )}
            </div>

            <div className="project-card-body">
              <div>
                <h3>{p.name}</h3>
                <p>{p.selected_format} · {p.selected_template_id}</p>
              </div>
              <span>
                <small>Updated</small>
                <b>{new Date(p.updated_at).toLocaleDateString([], { month: 'short', day: 'numeric' })}</b>
              </span>
            </div>
          </article>
        ))}
      </div>
    )}

    {toastMsg && (
      <div className="toast" style={{ position: 'fixed', bottom: '24px', right: '24px', zIndex: 100 }}>
        <span><Icon name="check"/></span>
        <div><b>Projects</b><p>{toastMsg}</p></div>
      </div>
    )}
  </div>
}

function Templates({
  setScreen,
  onSelectTemplate
}: {
  setScreen: (s: Screen) => void
  onSelectTemplate: (templateId: string) => void
}) {
  const [cat, setCat] = useState('All templates')
  const [platform, setPlatform] = useState('All platforms')
  const [ratio, setRatio] = useState('All ratios')
  const [search, setSearch] = useState('')
  const [templates, setTemplates] = useState<TemplateData[]>([])
  const [loading, setLoading] = useState(true)

  const loadTemplates = async () => {
    setLoading(true)
    const list = await getTemplates({
      category: cat,
      platform,
      ratio,
      q: search
    })
    setTemplates(list)
    setLoading(false)
  }

  useEffect(() => {
    loadTemplates()
  }, [cat, platform, ratio, search])

  const categoriesList = ['All templates', 'E-commerce', 'Fashion', 'Beauty', 'Electronics', 'Food', 'Lifestyle']

  return <div className="page">
    <div className="page-title template-title">
      <div>
        <Badge tone="purple">Curated library</Badge>
        <h1>Start with a design that works</h1>
        <p>Conversion-minded templates, ready for your product and brand.</p>
      </div>
    </div>

    <div className="template-tools">
      <div className="search-control">
        <Icon name="search"/>
        <input
          placeholder="Search templates by name, style, category..."
          value={search}
          onChange={e => setSearch(e.target.value)}
        />
      </div>
      <select value={platform} onChange={e => setPlatform(e.target.value)}>
        <option>All platforms</option>
        <option>Instagram</option>
        <option>Facebook</option>
        <option>TikTok</option>
        <option>Twitter/X</option>
      </select>
      <select value={ratio} onChange={e => setRatio(e.target.value)}>
        <option>All ratios</option>
        <option>1:1 Square</option>
        <option>9:16 Story</option>
        <option>4:5 Portrait</option>
        <option>1.91:1 Landscape</option>
      </select>
    </div>

    <div className="category-tabs">
      {categoriesList.map(x => (
        <button key={x} className={cat === x ? 'active' : ''} onClick={() => setCat(x)}>{x}</button>
      ))}
    </div>

    {loading ? (
      <div style={{ textAlign: 'center', padding: '48px', color: 'var(--muted)' }}>
        <span className="spinner dark"/> Loading templates...
      </div>
    ) : templates.length === 0 ? (
      <div style={{ textAlign: 'center', padding: '48px', border: '1px dashed var(--line)', borderRadius: '12px' }}>
        <p style={{ color: 'var(--muted)' }}>No templates match the selected filters.</p>
        <Button variant="secondary" onClick={() => { setCat('All templates'); setPlatform('All platforms'); setRatio('All ratios'); setSearch('') }}>
          Reset filters
        </Button>
      </div>
    ) : (
      <div className="library-grid">
        {templates.map((t) => (
          <article
            key={t.id}
            onClick={() => onSelectTemplate(t.id)}
            style={{ cursor: 'pointer' }}
          >
            <div className="library-preview real-art" style={{ background: t.preview_placeholder_color }}>
              <img src={`/templates/${t.id}.png`} alt={t.name}/>
              <span className="library-cat-pill">{t.category.toUpperCase()}</span>
              <button
                className="use-template"
                style={{ opacity: 1, transform: 'none' }}
                onClick={e => {
                  e.stopPropagation()
                  onSelectTemplate(t.id)
                }}
              >
                Use template <Icon name="arrow" size={15}/>
              </button>
            </div>
            <h3>{t.name}</h3>
            <p>{t.ratios.join(' · ')}</p>
          </article>
        ))}
      </div>
    )}
  </div>
}

function Billing({ onRefreshAll }: { onRefreshAll?: () => void }) {
  const [billing, setBilling] = useState<BillingStatusData | null>(null)
  const [loading, setLoading] = useState(true)
  const [actionLoading, setActionLoading] = useState(false)
  const [bannerMsg, setBannerMsg] = useState<{ tone: 'green' | 'orange'; text: string } | null>(null)

  const loadBilling = async () => {
    setLoading(true)
    try {
      const data = await getBillingStatus()
      setBilling(data)
    } catch (err: any) {
      setBannerMsg({ tone: 'orange', text: err?.message || 'Unable to load billing status.' })
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const checkout = params.get('checkout')
    const sessionId = params.get('session_id')

    if (checkout === 'success' && sessionId) {
      verifyStripeSession(sessionId)
        .then((data) => {
          setBilling(data)
          setBannerMsg({ tone: 'green', text: 'Stripe payment verified! Your Premium plan is now active.' })
          setLoading(false)
          onRefreshAll?.()
        })
        .catch((err: any) => {
          setBannerMsg({ tone: 'orange', text: err?.message || 'Could not verify Stripe session.' })
          loadBilling()
        })
      return
    }
    if (checkout === 'cancel') {
      setBannerMsg({ tone: 'orange', text: 'Stripe Checkout was canceled. You remain on your current plan.' })
    }
    loadBilling()
  }, [])

  const handleUpgrade = async () => {
    setActionLoading(true)
    setBannerMsg(null)
    try {
      const res = await createStripeCheckoutSession('premium')
      if (res.mode === 'stripe' && res.checkout_url) {
        window.location.href = res.checkout_url
        return
      }
      setBannerMsg({ tone: 'orange', text: res.message })
    } catch (err: any) {
      setBannerMsg({ tone: 'orange', text: err?.message || 'Could not launch Stripe Checkout.' })
    } finally {
      setActionLoading(false)
    }
  }

  const handleDemoUpgrade = async () => {
    setActionLoading(true)
    setBannerMsg(null)
    try {
      const data = await demoUpgradePlan()
      setBilling(data)
      setBannerMsg({ tone: 'green', text: 'Premium activated in local Stripe test mode!' })
      onRefreshAll?.()
    } catch (err: any) {
      setBannerMsg({ tone: 'orange', text: err?.message || 'Demo upgrade failed.' })
    } finally {
      setActionLoading(false)
    }
  }

  const handleCancel = async () => {
    if (!window.confirm('Cancel your Premium subscription and revert to the Free plan?')) return
    setActionLoading(true)
    setBannerMsg(null)
    try {
      const data = await cancelSubscriptionPlan()
      setBilling(data)
      setBannerMsg({ tone: 'orange', text: 'Subscription canceled. You are now on the Free plan.' })
      onRefreshAll?.()
    } catch (err: any) {
      setBannerMsg({ tone: 'orange', text: err?.message || 'Failed to cancel subscription.' })
    } finally {
      setActionLoading(false)
    }
  }

  const isPremium = billing?.plan === 'premium'
  const usedCount = billing?.monthly_usage_current ?? 0
  const limitCount = billing?.monthly_usage_limit ?? 5
  const usagePct = isPremium ? 100 : Math.min(100, Math.round((usedCount / limitCount) * 100))

  return <div className="page">
    <div className="page-title">
      <div>
        <h1>Plans & billing</h1>
        <p>Powered by Stripe Checkout — choose the plan that fits your creative workflow.</p>
      </div>
      {billing && (
        <Badge tone={billing.stripe_configured ? 'green' : 'orange'}>
          {billing.stripe_configured ? 'Stripe Connected' : 'Stripe Test Mode'}
        </Badge>
      )}
    </div>

    {bannerMsg && (
      <div
        className="panel"
        style={{
          padding: '12px 16px',
          marginBottom: '16px',
          borderColor: bannerMsg.tone === 'green' ? '#86efac' : '#fde68a',
          background: bannerMsg.tone === 'green' ? '#f0fdf4' : '#fffbeb',
          color: bannerMsg.tone === 'green' ? '#166534' : '#92400e',
          fontSize: '13px',
          fontWeight: 500
        }}
      >
        {bannerMsg.text}
      </div>
    )}

    <div className="billing-summary">
      <div>
        <span className="modal-icon"><Icon name="sparkles"/></span>
        <div>
          <small>CURRENT PLAN</small>
          <h2>{loading ? 'Loading...' : isPremium ? 'Premium workspace' : 'Free workspace'}</h2>
          <p>
            {isPremium
              ? `Unlimited ad sets · Renews ${billing?.current_period_end ? new Date(billing.current_period_end).toLocaleDateString() : 'monthly'}`
              : `${usedCount} of ${limitCount} ad sets used this month`}
          </p>
        </div>
      </div>
      <div className="billing-meter">
        <span><b>Monthly usage</b><small>{isPremium ? 'Unlimited' : 'Resets monthly'}</small></span>
        <div className="progress"><i style={{ width: `${usagePct}%` }}/></div>
        <b>{isPremium ? '∞' : `${usagePct}%`}</b>
      </div>
    </div>

    <div className="pricing-grid">
      <article className="price-card">
        <Badge>FREE</Badge>
        <h2>$0 <small>/ forever</small></h2>
        <p>Everything you need to test AdCraft.</p>
        {isPremium ? (
          <Button variant="secondary" disabled={actionLoading} onClick={handleCancel}>
            Switch to Free
          </Button>
        ) : (
          <Button variant="secondary" disabled>Current plan</Button>
        )}
        <ul>
          {['5 ad sets per month', '10 copy variations per set', 'Standard banner templates', 'PNG & JPG export'].map(x => (
            <li key={x}><Icon name="check" size={16}/>{x}</li>
          ))}
        </ul>
      </article>

      <article className="price-card featured">
        <span className="popular">MOST POPULAR</span>
        <Badge tone="purple">PREMIUM</Badge>
        <h2>$19 <small>/ month</small></h2>
        <p>For marketers ready to create at scale.</p>
        {isPremium ? (
          <Button variant="secondary" disabled={actionLoading} onClick={handleCancel}>
            {actionLoading ? 'Updating...' : 'Cancel subscription'}
          </Button>
        ) : (
          <div style={{ display: 'grid', gap: '8px' }}>
            <Button disabled={actionLoading || loading} onClick={handleUpgrade}>
              {actionLoading ? 'Redirecting...' : <>Upgrade with Stripe <Icon name="arrow"/></>}
            </Button>
            {billing && !billing.stripe_configured && (
              <Button variant="secondary" disabled={actionLoading} onClick={handleDemoUpgrade}>
                Simulate Payment (Test Mode)
              </Button>
            )}
          </div>
        )}
        <ul>
          {['Unlimited ad sets', 'All 6 templates & 4 formats', 'Brand kit and custom fonts', 'Priority AI copy generation', 'High-resolution exports'].map(x => (
            <li key={x}><Icon name="check" size={16}/>{x}</li>
          ))}
        </ul>
      </article>
    </div>

    <div className="panel billing-history">
      <div className="panel-head"><div><h2>Billing history</h2><p>Your Stripe invoices and payment status</p></div></div>
      {!billing || billing.payments.length === 0 ? (
        <div className="empty-inline">
          <span><Icon name="card"/></span>
          <div><b>No billing history yet</b><p>Your invoices will appear here after you upgrade.</p></div>
        </div>
      ) : (
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
            <thead>
              <tr style={{ textAlign: 'left', borderBottom: '1px solid var(--line)', color: 'var(--muted)' }}>
                <th style={{ padding: '10px 8px' }}>Date</th>
                <th style={{ padding: '10px 8px' }}>Description</th>
                <th style={{ padding: '10px 8px' }}>Amount</th>
                <th style={{ padding: '10px 8px' }}>Status</th>
              </tr>
            </thead>
            <tbody>
              {billing.payments.map(p => (
                <tr key={p.id} style={{ borderBottom: '1px solid var(--line)' }}>
                  <td style={{ padding: '10px 8px' }}>{new Date(p.created_at).toLocaleDateString()}</td>
                  <td style={{ padding: '10px 8px', fontWeight: 600 }}>{p.description || 'Premium Subscription'}</td>
                  <td style={{ padding: '10px 8px' }}>${(p.amount_cents / 100).toFixed(2)} {p.currency.toUpperCase()}</td>
                  <td style={{ padding: '10px 8px' }}>
                    <Badge tone={p.status === 'paid' ? 'green' : 'purple'}>{p.status.toUpperCase()}</Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  </div>
}

const BRAND_FONT_MAP: Record<string, string> = {
  'Inter Bold': "'Inter', 'Segoe UI', sans-serif",
  'DM Sans Bold': "'DM Sans', 'Trebuchet MS', sans-serif",
  'Segoe UI Bold': "'Segoe UI', sans-serif",
  'Georgia Bold': "Georgia, serif",
  'Arial Bold': "Arial, sans-serif",
  'Trebuchet Bold': "'Trebuchet MS', sans-serif",
  'Verdana Bold': "Verdana, sans-serif",
  'Impact': "Impact, sans-serif",
  'Inter Regular': "'Inter', 'Segoe UI', sans-serif",
  'DM Sans Regular': "'DM Sans', 'Trebuchet MS', sans-serif",
  'Segoe UI Regular': "'Segoe UI', sans-serif",
  'Georgia Regular': "Georgia, serif",
  'Arial Regular': "Arial, sans-serif",
  'Trebuchet Regular': "'Trebuchet MS', sans-serif",
  'Verdana Regular': "Verdana, sans-serif"
}

const BRAND_PRESET_PALETTES = [
  { name: 'Midnight Indigo', colors: ['#17213D', '#5B5FEF', '#F0FF6B', '#EEE9DE'] },
  { name: 'Coral Flash', colors: ['#1A1025', '#EB5757', '#FFD166', '#FFF5F5'] },
  { name: 'Forest Organic', colors: ['#1E392A', '#E5A93C', '#DCE8E0', '#0F2117'] },
  { name: 'Minimal Cream', colors: ['#FAF7F2', '#1A1A1A', '#C8B8A6', '#6E6E6E'] },
  { name: 'Electric Sport', colors: ['#0B0C10', '#66FCF1', '#45A29E', '#C5C6C7'] }
]

function Settings({
  brand = false,
  brandKit,
  settings,
  onRefreshBrandKit,
  onRefreshSettings,
  onApplyBrandInStudio
}: {
  brand?: boolean
  brandKit: BrandKitData | null
  settings: SettingsData | null
  onRefreshBrandKit: () => void
  onRefreshSettings: () => void
  onApplyBrandInStudio?: (colors: string[]) => void
}) {
  const [tab, setTab] = useState(brand ? 'Brand kit' : 'Profile')
  const [brandName, setBrandName] = useState(brandKit?.brand_name || 'Aura Labs')
  const [website, setWebsite] = useState(brandKit?.website || 'auralabs.com')
  const [logoUrl, setLogoUrl] = useState(brandKit?.logo_url || '')
  const [colors, setColors] = useState<string[]>(brandKit?.colors || ['#17213D', '#F0FF6B', '#EEE9DE', '#5B5FEF'])
  const [newColorHex, setNewColorHex] = useState('#3B82F6')
  const [headlineFont, setHeadlineFont] = useState(brandKit?.headline_font || 'Inter Bold')
  const [bodyFont, setBodyFont] = useState(brandKit?.body_font || 'Inter Regular')
  const [defaultCta, setDefaultCta] = useState(brandKit?.default_cta || 'Shop Now')

  // Profile / Settings
  const [firstName, setFirstName] = useState(settings?.first_name || 'Aezad')
  const [lastName, setLastName] = useState(settings?.last_name || 'Ali')
  const [email, setEmail] = useState(settings?.email || 'aezad@auralabs.com')
  const [role, setRole] = useState(settings?.role || 'Marketing Manager')
  const [avatarUrl, setAvatarUrl] = useState(settings?.avatar_url || '')
  const [defaultTone, setDefaultTone] = useState(settings?.default_tone || 'Confident & modern')
  const [defaultLanguage, setDefaultLanguage] = useState(settings?.default_language || 'English (US)')
  const [defaultFormat, setDefaultFormat] = useState(settings?.default_format || '1080x1080')
  const [defaultTemplate, setDefaultTemplate] = useState(settings?.default_template || 'product_focus')
  const [notifyUpdates, setNotifyUpdates] = useState(settings?.notify_product_updates ?? true)
  const [notifyComplete, setNotifyComplete] = useState(settings?.notify_generation_complete ?? true)

  const [saving, setSaving] = useState(false)
  const [uploadingLogo, setUploadingLogo] = useState(false)
  const [uploadingAvatar, setUploadingAvatar] = useState(false)
  const [toastMsg, setToastMsg] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const avatarInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    setTab(brand ? 'Brand kit' : 'Profile')
  }, [brand])

  useEffect(() => {
    if (brandKit) {
      setBrandName(brandKit.brand_name)
      setWebsite(brandKit.website)
      setLogoUrl(brandKit.logo_url)
      setColors(brandKit.colors)
      setHeadlineFont(brandKit.headline_font)
      setBodyFont(brandKit.body_font)
      setDefaultCta(brandKit.default_cta || 'Shop Now')
    }
  }, [brandKit])

  useEffect(() => {
    if (settings) {
      setFirstName(settings.first_name)
      setLastName(settings.last_name)
      setEmail(settings.email)
      setRole(settings.role)
      setAvatarUrl(settings.avatar_url || '')
      setDefaultTone(settings.default_tone)
      setDefaultLanguage(settings.default_language)
      setDefaultFormat(settings.default_format || '1080x1080')
      setDefaultTemplate(settings.default_template || 'product_focus')
      setNotifyUpdates(settings.notify_product_updates)
      setNotifyComplete(settings.notify_generation_complete)
    }
  }, [settings])

  const showToast = (msg: string) => {
    setToastMsg(msg)
    window.setTimeout(() => setToastMsg(null), 3000)
  }

  const handleSaveBrandKit = async () => {
    setSaving(true)
    try {
      await saveBrandKit({
        brand_name: brandName,
        website,
        logo_url: logoUrl,
        colors,
        headline_font: headlineFont,
        body_font: bodyFont,
        default_cta: defaultCta
      })
      onRefreshBrandKit()
      showToast('Brand Kit saved and synced to Banner Engine!')
    } catch (e: any) {
      showToast(`Error: ${e.message || 'Failed to save Brand Kit'}`)
    } finally {
      setSaving(false)
    }
  }

  const handleSaveSettings = async () => {
    setSaving(true)
    try {
      await saveSettings({
        first_name: firstName,
        last_name: lastName,
        email,
        role,
        avatar_url: avatarUrl,
        default_tone: defaultTone,
        default_language: defaultLanguage,
        default_format: defaultFormat,
        default_template: defaultTemplate,
        notify_product_updates: notifyUpdates,
        notify_generation_complete: notifyComplete
      })
      onRefreshSettings()
      showToast('Settings saved successfully!')
    } catch (e: any) {
      showToast(`Error: ${e.message || 'Failed to save Settings'}`)
    } finally {
      setSaving(false)
    }
  }

  const handleLogoUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploadingLogo(true)
    try {
      const res = await uploadBrandLogo(file)
      setLogoUrl(res.logo_url)
      onRefreshBrandKit()
      showToast('Logo uploaded and linked to banners!')
    } catch (err: any) {
      showToast(`Upload failed: ${err.message}`)
    } finally {
      setUploadingLogo(false)
      if (fileInputRef.current) fileInputRef.current.value = ''
    }
  }

  const handleRemoveLogo = async () => {
    try {
      await removeBrandLogo()
      setLogoUrl('')
      onRefreshBrandKit()
      showToast('Brand logo removed.')
    } catch (err: any) {
      showToast(`Error: ${err.message}`)
    }
  }

  const handleAvatarUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploadingAvatar(true)
    try {
      const res = await uploadUserAvatar(file)
      setAvatarUrl(res.avatar_url)
      onRefreshSettings()
      showToast('Profile photo updated!')
    } catch (err: any) {
      showToast(`Upload failed: ${err.message}`)
    } finally {
      setUploadingAvatar(false)
      if (avatarInputRef.current) avatarInputRef.current.value = ''
    }
  }

  const handleRemoveAvatar = async () => {
    try {
      await removeUserAvatar()
      setAvatarUrl('')
      onRefreshSettings()
      showToast('Profile photo removed.')
    } catch (err: any) {
      showToast(`Error: ${err.message}`)
    }
  }

  const handleAddColor = () => {
    if (colors.length >= 5) {
      showToast('Maximum of 5 brand colors reached.')
      return
    }
    const clean = newColorHex.trim().toUpperCase()
    if (/^#[0-9A-F]{6}$/.test(clean)) {
      setColors([...colors, clean])
      showToast(`Added ${clean} to brand palette.`)
    } else {
      showToast('Enter a valid 6-digit hex color (e.g. #3B82F6).')
    }
  }

  const handleUpdateColor = (idx: number, hex: string) => {
    const updated = [...colors]
    updated[idx] = hex.toUpperCase()
    setColors(updated)
  }

  const handleRemoveColor = (idx: number) => {
    if (colors.length <= 1) {
      showToast('Keep at least one brand color.')
      return
    }
    setColors(colors.filter((_, i) => i !== idx))
  }

  const handleClearCache = () => {
    try {
      localStorage.removeItem('adcraft_stats')
      localStorage.removeItem('adcraft_brand')
      localStorage.removeItem('adcraft_settings')
      localStorage.removeItem('adcraft_fav_copies')
      onRefreshBrandKit()
      onRefreshSettings()
      showToast('Local cache cleared and refreshed from database.')
    } catch {
      showToast('Could not clear local cache.')
    }
  }

  const primaryBg = colors[0] || '#17213D'
  const accentColor = colors[1] || '#F0FF6B'
  const isBgLight = (() => {
    const h = primaryBg.replace('#', '')
    if (h.length !== 6) return false
    const r = parseInt(h.slice(0, 2), 16)
    const g = parseInt(h.slice(2, 4), 16)
    const b = parseInt(h.slice(4, 6), 16)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255 > 0.58
  })()
  const isAccentLight = (() => {
    const h = accentColor.replace('#', '')
    if (h.length !== 6) return false
    const r = parseInt(h.slice(0, 2), 16)
    const g = parseInt(h.slice(2, 4), 16)
    const b = parseInt(h.slice(4, 6), 16)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255 > 0.58
  })()

  const tabs = brand
    ? ['Brand kit', 'Logos', 'Colors', 'Typography']
    : ['Profile', 'Preferences', 'Notifications', 'Security']

  return <div className="page">
    <div className="page-title">
      <div>
        <h1>{brand ? 'Brand Kit' : 'Settings'}</h1>
        <p>{brand ? 'Keep every generated asset unmistakably yours.' : 'Manage your account and workspace preferences.'}</p>
      </div>
      <div style={{ display: 'flex', gap: '8px' }}>
        {brand && onApplyBrandInStudio && (
          <Button
            variant="secondary"
            icon="sparkles"
            onClick={async () => {
              await handleSaveBrandKit()
              onApplyBrandInStudio(colors)
            }}
          >
            Preview in Studio
          </Button>
        )}
        <Button onClick={brand ? handleSaveBrandKit : handleSaveSettings} disabled={saving}>
          {saving ? 'Saving...' : 'Save changes'}
        </Button>
      </div>
    </div>

    <div className="settings-tabs">
      {tabs.map(x => <button key={x} className={tab === x ? 'active' : ''} onClick={() => setTab(x)}>{x}</button>)}
    </div>

    {brand ? (
      <>
        <input
          type="file"
          ref={fileInputRef}
          style={{ display: 'none' }}
          accept="image/png,image/jpeg,image/svg+xml,image/webp"
          onChange={handleLogoUpload}
        />

        {tab === 'Brand kit' && (
          <div className="settings-grid">
            <section className="panel settings-panel">
              <h2>Brand identity</h2><p>Applied automatically to new creative projects and banners.</p>
              <label className="field">
                <span>BRAND NAME</span>
                <input value={brandName} onChange={e => setBrandName(e.target.value)} placeholder="e.g. Aura Labs"/>
              </label>
              <label className="field">
                <span>WEBSITE</span>
                <input value={website} onChange={e => setWebsite(e.target.value)} placeholder="e.g. auralabs.com"/>
              </label>
              <label className="field">
                <span>DEFAULT CALL TO ACTION</span>
                <input value={defaultCta} onChange={e => setDefaultCta(e.target.value)} placeholder="e.g. Shop Now"/>
              </label>
              <div className="logo-upload">
                <span className="brand-logo" style={{ overflow: 'hidden', padding: logoUrl ? 6 : 0, background: logoUrl ? '#ffffff' : primaryBg, border: '1px solid var(--line)' }}>
                  {logoUrl ? (
                    <img src={logoUrl} alt="Logo" style={{ width: '100%', height: '100%', objectFit: 'contain' }}/>
                  ) : (
                    (brandName || 'BRAND').slice(0, 4).toUpperCase()
                  )}
                </span>
                <div>
                  <b>Primary logo</b>
                  <p>SVG, PNG, WEBP or JPG · Max 5 MB</p>
                  <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                    <Button variant="secondary" icon="upload" onClick={() => fileInputRef.current?.click()} disabled={uploadingLogo}>
                      {uploadingLogo ? 'Uploading...' : (logoUrl ? 'Replace logo' : 'Upload logo')}
                    </Button>
                    {logoUrl && (
                      <Button variant="ghost" icon="trash" onClick={handleRemoveLogo}>Remove</Button>
                    )}
                  </div>
                </div>
              </div>
            </section>

            <section className="panel settings-panel">
              <h2>Live brand preview</h2><p>How your brand kit renders on generated social banners.</p>
              <div style={{
                background: primaryBg,
                color: isBgLight ? '#0f172a' : '#ffffff',
                borderRadius: '14px',
                padding: '24px',
                marginBottom: '20px',
                border: '1px solid rgba(0,0,0,0.08)',
                display: 'grid',
                gap: '14px'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  {logoUrl ? (
                    <div style={{ background: 'rgba(255,255,255,0.92)', padding: '6px 10px', borderRadius: '8px', display: 'inline-flex', alignItems: 'center' }}>
                      <img src={logoUrl} alt="Brand" style={{ height: '24px', maxWidth: '110px', objectFit: 'contain' }}/>
                    </div>
                  ) : (
                    <span style={{ fontFamily: BRAND_FONT_MAP[headlineFont], fontSize: '11px', fontWeight: 800, letterSpacing: '0.08em' }}>
                      {(brandName || 'YOUR BRAND').toUpperCase()}
                    </span>
                  )}
                  <span style={{ fontSize: '10px', opacity: 0.75 }}>{website}</span>
                </div>
                <div>
                  <div style={{ fontFamily: BRAND_FONT_MAP[headlineFont], fontSize: '20px', fontWeight: 800, lineHeight: 1.15, marginBottom: '6px' }}>
                    Make every ad unmistakably yours.
                  </div>
                  <div style={{ fontFamily: BRAND_FONT_MAP[bodyFont], fontSize: '12px', opacity: 0.82 }}>
                    Cohesive logos, typography, and colors rendered automatically across all 6 templates.
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <span style={{
                    background: accentColor,
                    color: isAccentLight ? '#0f172a' : '#ffffff',
                    padding: '8px 16px',
                    borderRadius: '8px',
                    fontSize: '11px',
                    fontWeight: 700,
                    fontFamily: BRAND_FONT_MAP[headlineFont]
                  }}>
                    {(defaultCta || 'Shop Now').toUpperCase()} →
                  </span>
                  <div style={{ display: 'flex', gap: '4px' }}>
                    {colors.map((c, idx) => (
                      <span key={c + idx} style={{ width: '14px', height: '14px', borderRadius: '50%', background: c, border: '1px solid rgba(255,255,255,0.4)' }}/>
                    ))}
                  </div>
                </div>
              </div>

              <div className="swatches" style={{ marginBottom: '12px' }}>
                {colors.map((x, idx) => (
                  <button
                    key={x + idx}
                    type="button"
                    onClick={() => handleRemoveColor(idx)}
                    title="Click to remove color"
                  >
                    <i style={{ background: x }}/>
                    <span>{x}</span>
                  </button>
                ))}
                <button type="button" className="add-swatch" onClick={() => setTab('Colors')} title="Customize colors"><Icon name="edit" size={14}/></button>
              </div>
              <small style={{ color: 'var(--muted)', fontSize: '11px' }}>
                Headline: <b>{headlineFont}</b> · Body: <b>{bodyFont}</b>
              </small>
            </section>
          </div>
        )}

        {tab === 'Logos' && (
          <div className="settings-grid">
            <section className="panel settings-panel">
              <h2>Brand logo asset</h2><p>Upload a transparent PNG, SVG, WEBP, or JPG logo (max 5 MB).</p>
              <div style={{ display: 'grid', gap: '14px' }}>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                  <div style={{ padding: '24px', borderRadius: '12px', background: '#f8fafc', border: '1px solid var(--line)', display: 'grid', placeItems: 'center', minHeight: '140px' }}>
                    {logoUrl ? (
                      <img src={logoUrl} alt="Light preview" style={{ maxHeight: '72px', maxWidth: '100%', objectFit: 'contain' }}/>
                    ) : (
                      <span style={{ color: 'var(--muted)', fontSize: '12px' }}>Light canvas preview</span>
                    )}
                  </div>
                  <div style={{ padding: '24px', borderRadius: '12px', background: '#0f172a', border: '1px solid var(--line)', display: 'grid', placeItems: 'center', minHeight: '140px' }}>
                    {logoUrl ? (
                      <div style={{ background: 'rgba(255,255,255,0.92)', padding: '10px 14px', borderRadius: '10px' }}>
                        <img src={logoUrl} alt="Dark preview" style={{ maxHeight: '56px', maxWidth: '100%', objectFit: 'contain' }}/>
                      </div>
                    ) : (
                      <span style={{ color: '#94a3b8', fontSize: '12px' }}>Dark canvas preview</span>
                    )}
                  </div>
                </div>
                <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
                  <Button icon="upload" onClick={() => fileInputRef.current?.click()} disabled={uploadingLogo}>
                    {uploadingLogo ? 'Uploading...' : (logoUrl ? 'Replace logo file' : 'Upload logo file')}
                  </Button>
                  {logoUrl && (
                    <Button variant="secondary" icon="trash" onClick={handleRemoveLogo}>Remove logo</Button>
                  )}
                </div>
              </div>
            </section>
            <section className="panel settings-panel">
              <h2>Direct logo URL</h2><p>Or link a hosted logo URL directly.</p>
              <label className="field">
                <span>LOGO URL</span>
                <input value={logoUrl} onChange={e => setLogoUrl(e.target.value)} placeholder="https://... or /static/uploads/..."/>
              </label>
              <p style={{ marginTop: '10px', fontSize: '12px', color: 'var(--muted)', lineHeight: 1.5 }}>
                All 6 banner templates automatically display your logo inside a crisp pill badge in the top-left corner. You can toggle logo visibility anytime inside the Studio Layers panel.
              </p>
            </section>
          </div>
        )}

        {tab === 'Colors' && (
          <div className="settings-grid">
            <section className="panel settings-panel">
              <h2>Color palette ({colors.length}/5)</h2><p>First color sets the primary background; second sets accent glows & CTA buttons.</p>
              <div style={{ display: 'grid', gap: '10px', marginBottom: '18px' }}>
                {colors.map((hex, idx) => (
                  <div key={idx} style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '8px 12px', border: '1px solid var(--line)', borderRadius: '10px', background: 'var(--surface)' }}>
                    <input
                      type="color"
                      value={/^#[0-9A-Fa-f]{6}$/.test(hex) ? hex : '#17213D'}
                      onChange={e => handleUpdateColor(idx, e.target.value)}
                      style={{ width: '36px', height: '32px', border: 'none', background: 'none', cursor: 'pointer', padding: 0 }}
                    />
                    <input
                      value={hex}
                      onChange={e => handleUpdateColor(idx, e.target.value)}
                      style={{ width: '100px', border: '1px solid var(--line)', borderRadius: '6px', padding: '5px 8px', fontSize: '12px', fontFamily: 'monospace' }}
                    />
                    <Badge tone={idx === 0 ? 'purple' : idx === 1 ? 'green' : 'neutral'}>
                      {idx === 0 ? 'Primary BG' : idx === 1 ? 'Accent / CTA' : `Color ${idx + 1}`}
                    </Badge>
                    <button
                      type="button"
                      onClick={() => handleRemoveColor(idx)}
                      style={{ marginLeft: 'auto', border: 0, background: 'transparent', color: 'var(--muted)', cursor: 'pointer' }}
                      title="Remove color"
                    >
                      <Icon name="trash" size={16}/>
                    </button>
                  </div>
                ))}
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', paddingTop: '12px', borderTop: '1px solid var(--line)' }}>
                <input
                  type="color"
                  value={/^#[0-9A-Fa-f]{6}$/.test(newColorHex) ? newColorHex : '#3B82F6'}
                  onChange={e => setNewColorHex(e.target.value.toUpperCase())}
                  style={{ width: '38px', height: '34px', border: 'none', background: 'none', cursor: 'pointer', padding: 0 }}
                />
                <input
                  value={newColorHex}
                  onChange={e => setNewColorHex(e.target.value.toUpperCase())}
                  placeholder="#3B82F6"
                  style={{ width: '110px', border: '1px solid var(--line)', borderRadius: '8px', padding: '7px 10px', fontSize: '12px', fontFamily: 'monospace' }}
                />
                <Button variant="secondary" icon="plus" onClick={handleAddColor} disabled={colors.length >= 5}>
                  Add color
                </Button>
              </div>
            </section>

            <section className="panel settings-panel">
              <h2>Curated preset palettes</h2><p>Click a preset to instantly replace your brand colors.</p>
              <div style={{ display: 'grid', gap: '10px' }}>
                {BRAND_PRESET_PALETTES.map(preset => (
                  <button
                    key={preset.name}
                    type="button"
                    onClick={() => {
                      setColors(preset.colors)
                      showToast(`Applied ${preset.name} palette. Click Save changes to persist.`)
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: '12px 14px',
                      border: '1px solid var(--line)',
                      borderRadius: '10px',
                      background: 'var(--surface)',
                      cursor: 'pointer'
                    }}
                  >
                    <b style={{ fontSize: '12px', color: 'var(--ink)' }}>{preset.name}</b>
                    <div style={{ display: 'flex', gap: '4px' }}>
                      {preset.colors.map(c => (
                        <span key={c} style={{ width: '24px', height: '24px', borderRadius: '6px', background: c, border: '1px solid rgba(0,0,0,0.1)' }}/>
                      ))}
                    </div>
                  </button>
                ))}
              </div>
            </section>
          </div>
        )}

        {tab === 'Typography' && (
          <div className="settings-grid">
            <section className="panel settings-panel">
              <h2>Font pairing</h2><p>Choose fonts rendered directly by the banner engine.</p>
              <div className="font-sample">
                <span style={{ flex: 1 }}>
                  <small>HEADLINE FONT</small>
                  <select value={headlineFont} onChange={e => setHeadlineFont(e.target.value)} style={{ border: 0, fontWeight: 700, fontSize: '14px', background: 'transparent' }}>
                    <option>Inter Bold</option>
                    <option>DM Sans Bold</option>
                    <option>Segoe UI Bold</option>
                    <option>Georgia Bold</option>
                    <option>Trebuchet Bold</option>
                    <option>Arial Bold</option>
                    <option>Verdana Bold</option>
                    <option>Impact</option>
                  </select>
                </span>
                <strong style={{ fontFamily: BRAND_FONT_MAP[headlineFont] }}>Aa</strong>
              </div>
              <div className="font-sample">
                <span style={{ flex: 1 }}>
                  <small>BODY FONT</small>
                  <select value={bodyFont} onChange={e => setBodyFont(e.target.value)} style={{ border: 0, fontSize: '14px', background: 'transparent' }}>
                    <option>Inter Regular</option>
                    <option>DM Sans Regular</option>
                    <option>Segoe UI Regular</option>
                    <option>Georgia Regular</option>
                    <option>Trebuchet Regular</option>
                    <option>Arial Regular</option>
                    <option>Verdana Regular</option>
                  </select>
                </span>
                <strong className="regular" style={{ fontFamily: BRAND_FONT_MAP[bodyFont] }}>Aa</strong>
              </div>
            </section>

            <section className="panel settings-panel">
              <h2>Typography specimen</h2><p>Live preview of your selected heading & body pairing.</p>
              <div style={{ padding: '20px', borderRadius: '12px', background: '#f8fafc', border: '1px solid var(--line)', display: 'grid', gap: '12px' }}>
                <div style={{ fontFamily: BRAND_FONT_MAP[headlineFont], fontSize: '26px', fontWeight: 800, lineHeight: 1.15, color: 'var(--ink)' }}>
                  Your focus deserves better.
                </div>
                <div style={{ fontFamily: BRAND_FONT_MAP[bodyFont], fontSize: '14px', lineHeight: 1.6, color: 'var(--muted)' }}>
                  Great ad creative pairs a bold, scannable headline with clean supporting copy that drives action. Changes apply to every generated banner once saved.
                </div>
                <div>
                  <span style={{ display: 'inline-block', padding: '8px 16px', borderRadius: '8px', background: primaryBg, color: isBgLight ? '#0f172a' : '#fff', fontFamily: BRAND_FONT_MAP[headlineFont], fontSize: '11px', fontWeight: 700 }}>
                    {(defaultCta || 'Shop Now').toUpperCase()} →
                  </span>
                </div>
              </div>
            </section>
          </div>
        )}
      </>
    ) : (
      <>
        <input
          type="file"
          ref={avatarInputRef}
          style={{ display: 'none' }}
          accept="image/png,image/jpeg,image/webp"
          onChange={handleAvatarUpload}
        />

        {tab === 'Profile' && (
          <div className="settings-grid">
            <section className="panel settings-panel">
              <h2>Personal information</h2><p>Update your profile and contact details.</p>
              <div className="profile-photo">
                <span className="avatar large" style={{ overflow: 'hidden' }}>
                  {avatarUrl ? (
                    <img src={avatarUrl} alt="Avatar" style={{ width: '100%', height: '100%', objectFit: 'cover' }}/>
                  ) : (
                    `${firstName[0] || 'A'}${lastName[0] || 'A'}`
                  )}
                </span>
                <div>
                  <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                    <Button variant="secondary" icon="upload" onClick={() => avatarInputRef.current?.click()} disabled={uploadingAvatar}>
                      {uploadingAvatar ? 'Uploading...' : 'Change photo'}
                    </Button>
                    {avatarUrl && (
                      <Button variant="ghost" icon="trash" onClick={handleRemoveAvatar}>Remove</Button>
                    )}
                  </div>
                  <p>JPG, PNG or WEBP · Max 2 MB</p>
                </div>
              </div>
              <div className="form-grid">
                <label className="field">
                  <span>FIRST NAME</span>
                  <input value={firstName} onChange={e => setFirstName(e.target.value)}/>
                </label>
                <label className="field">
                  <span>LAST NAME</span>
                  <input value={lastName} onChange={e => setLastName(e.target.value)}/>
                </label>
                <label className="field full">
                  <span>EMAIL ADDRESS</span>
                  <input value={email} onChange={e => setEmail(e.target.value)}/>
                </label>
                <label className="field full">
                  <span>ROLE</span>
                  <select value={role} onChange={e => setRole(e.target.value)}>
                    <option>Marketing Manager</option>
                    <option>Founder</option>
                    <option>Designer</option>
                    <option>Content Creator</option>
                  </select>
                </label>
              </div>
            </section>

            <section className="panel settings-panel">
              <h2>Workspace defaults</h2><p>Quick preview of your active creative defaults.</p>
              <div style={{ display: 'grid', gap: '12px' }}>
                <div style={{ padding: '12px', borderRadius: '10px', background: '#f8fafc', border: '1px solid var(--line)', fontSize: '12px', display: 'grid', gap: '6px' }}>
                  <div><b>Default Tone:</b> {defaultTone}</div>
                  <div><b>Default Language:</b> {defaultLanguage}</div>
                  <div><b>Default Format:</b> {defaultFormat}</div>
                  <div><b>Default Template:</b> {defaultTemplate}</div>
                </div>
                <Button variant="secondary" onClick={() => setTab('Preferences')}>Customize defaults →</Button>
              </div>
            </section>
          </div>
        )}

        {tab === 'Preferences' && (
          <div className="settings-grid">
            <section className="panel settings-panel">
              <h2>Copy generation defaults</h2><p>Applied automatically on the Product Review step.</p>
              <label className="field">
                <span>DEFAULT TONE</span>
                <select value={defaultTone} onChange={e => setDefaultTone(e.target.value)}>
                  <option>Confident & modern</option>
                  <option>Playful & energetic</option>
                  <option>Premium & refined</option>
                </select>
              </label>
              <label className="field">
                <span>DEFAULT LANGUAGE</span>
                <select value={defaultLanguage} onChange={e => setDefaultLanguage(e.target.value)}>
                  <option>English (US)</option>
                  <option>English (UK)</option>
                  <option>Spanish</option>
                  <option>Urdu (Roman)</option>
                </select>
              </label>
            </section>

            <section className="panel settings-panel">
              <h2>Banner studio defaults</h2><p>Pre-selected format and template when creating new ads.</p>
              <label className="field">
                <span>DEFAULT FORMAT</span>
                <select value={defaultFormat} onChange={e => setDefaultFormat(e.target.value)}>
                  <option value="1080x1080">Instagram Square 1:1 (1080×1080)</option>
                  <option value="1080x1920">Story / Reels 9:16 (1080×1920)</option>
                  <option value="1080x1350">Instagram Portrait 4:5 (1080×1350)</option>
                  <option value="1200x630">Facebook Feed 1.91:1 (1200×630)</option>
                </select>
              </label>
              <label className="field">
                <span>DEFAULT TEMPLATE</span>
                <select value={defaultTemplate} onChange={e => setDefaultTemplate(e.target.value)}>
                  <option value="product_focus">Product Focus</option>
                  <option value="promotional">Promotional Offer</option>
                  <option value="modern_social">Modern Social</option>
                  <option value="minimal_chic">Minimalist Chic</option>
                  <option value="bold_motion">Bold Movement</option>
                  <option value="fresh_gourmet">Fresh Gourmet</option>
                </select>
              </label>
            </section>
          </div>
        )}

        {tab === 'Notifications' && (
          <div className="settings-grid">
            <section className="panel settings-panel">
              <h2>Notification preferences</h2><p>Choose which workspace events notify you.</p>
              <div className="toggle-row">
                <span><b>Product updates</b><small>Feature news and practical tips</small></span>
                <button className={`toggle ${notifyUpdates ? 'on' : ''}`} onClick={() => setNotifyUpdates(!notifyUpdates)}><i/></button>
              </div>
              <div className="toggle-row">
                <span><b>Generation complete</b><small>Notify me when assets are ready</small></span>
                <button className={`toggle ${notifyComplete ? 'on' : ''}`} onClick={() => setNotifyComplete(!notifyComplete)}><i/></button>
              </div>
            </section>
            <section className="panel settings-panel">
              <h2>Inbox maintenance</h2><p>Clear unread badges across your notification center.</p>
              <Button variant="secondary" icon="check" onClick={async () => {
                await markAllNotificationsRead()
                onRefreshSettings()
                showToast('All notifications marked as read!')
              }}>
                Mark all notifications as read
              </Button>
            </section>
          </div>
        )}

        {tab === 'Security' && (
          <div className="settings-grid">
            <section className="panel settings-panel">
              <h2>Workspace security</h2><p>Local-first FYP workspace running on your device.</p>
              <div style={{ display: 'grid', gap: '10px', fontSize: '12px', color: 'var(--muted)' }}>
                <div style={{ padding: '12px', borderRadius: '10px', background: '#ecfdf5', border: '1px solid #a7f3d0', color: '#065f46' }}>
                  <b>Database:</b> SQLite persistence active (local backend)
                </div>
                <div style={{ padding: '12px', borderRadius: '10px', background: '#f8fafc', border: '1px solid var(--line)' }}>
                  <b>Active User:</b> {firstName} {lastName} ({email})
                </div>
              </div>
            </section>
            <section className="panel settings-panel">
              <h2>Local cache & sync</h2><p>Refresh cached dashboard, brand kit, and settings data from the backend database.</p>
              <Button variant="secondary" icon="refresh" onClick={handleClearCache}>
                Clear cache & resync
              </Button>
            </section>
          </div>
        )}
      </>
    )}

    {toastMsg && (
      <div className="toast" style={{ position: 'fixed', bottom: '24px', right: '24px', zIndex: 100 }}>
        <span><Icon name="check"/></span>
        <div><b>{brand ? 'Brand Kit' : 'Settings'}</b><p>{toastMsg}</p></div>
      </div>
    )}
  </div>
}

function AdminPortal({
  authUser,
  setScreen,
}: {
  authUser: AuthUserData
  setScreen: (s: Screen) => void
}) {
  const [overview, setOverview] = useState<AdminOverviewData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [toastMsg, setToastMsg] = useState<string | null>(null)

  const showToast = (msg: string) => {
    setToastMsg(msg)
    window.setTimeout(() => setToastMsg(null), 2500)
  }

  const isAdmin = (authUser?.role || '').trim().toLowerCase() === 'admin'

  const loadOverview = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await getAdminOverview()
      setOverview(data)
    } catch (err: any) {
      setError(err.message || 'Unable to load admin telemetry.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (isAdmin) {
      loadOverview()
    } else {
      setLoading(false)
    }
  }, [isAdmin])

  if (!isAdmin) {
    return (
      <div className="page">
        <div className="panel" style={{ padding: '40px', textAlign: 'center', maxWidth: '520px', margin: '40px auto' }}>
          <Icon name="shield" size={32}/>
          <h2 style={{ margin: '12px 0 8px' }}>403 — Admin Access Required</h2>
          <p style={{ color: 'var(--muted)', marginBottom: '20px' }}>
            Your current role ({authUser.role}) does not have permission to access the Admin Workstation.
          </p>
          <Button onClick={() => setScreen('dashboard')}>Return to Dashboard</Button>
        </div>
      </div>
    )
  }

  const handleRoleChange = async (userId: string, newRole: string) => {
    try {
      await updateAdminUserRole(userId, newRole)
      showToast(`Updated role to ${newRole}.`)
      loadOverview()
    } catch (err: any) {
      showToast(err.message || 'Failed to update role.')
    }
  }

  const handleDeleteUser = async (userId: string, email: string) => {
    if (!window.confirm(`Remove user ${email} and all their workspace data?`)) return
    try {
      await deleteAdminUser(userId)
      showToast(`Removed user ${email}.`)
      loadOverview()
    } catch (err: any) {
      showToast(err.message || 'Failed to remove user.')
    }
  }

  const maxTpl = Math.max(1, ...(overview?.template_distribution.map(t => t.count) || [1]))
  const maxFmt = Math.max(1, ...(overview?.format_distribution.map(f => f.count) || [1]))

  return (
    <div className="page">
      <div className="page-title">
        <div>
          <h1>Admin Workstation (RBAC)</h1>
          <p>System-wide governance analytics, telemetry charts, and role-based user management.</p>
        </div>
        <Button variant="secondary" icon="refresh" onClick={loadOverview}>Refresh Telemetry</Button>
      </div>

      {loading ? (
        <div style={{ padding: '48px', textAlign: 'center', color: 'var(--muted)' }}>
          <span className="spinner dark"/> Loading governance telemetry...
        </div>
      ) : error ? (
        <div className="panel" style={{ padding: '24px', color: 'var(--danger)' }}>{error}</div>
      ) : overview && (
        <>
          <div className="kpi-grid">
            <div className="kpi">
              <div className="kpi-label">Registered Users</div>
              <div className="kpi-value">{overview.total_users}</div>
              <div className="kpi-sub">Multi-tenant accounts</div>
            </div>
            <div className="kpi">
              <div className="kpi-label">Total Campaigns</div>
              <div className="kpi-value">{overview.total_projects}</div>
              <div className="kpi-sub">Across all tenants</div>
            </div>
            <div className="kpi">
              <div className="kpi-label">Ads Generated</div>
              <div className="kpi-value">{overview.total_ads_generated}</div>
              <div className="kpi-sub">{overview.total_downloads} total exports</div>
            </div>
            <div className="kpi">
              <div className="kpi-label">Active JWT Sessions</div>
              <div className="kpi-value">{overview.active_sessions}</div>
              <div className="kpi-sub">Unexpired tokens</div>
            </div>
          </div>

          <div className="settings-grid" style={{ marginTop: '20px' }}>
            <section className="panel settings-panel">
              <h2>Template Usage Telemetry</h2>
              <p>Distribution of banner templates across all campaigns.</p>
              <div style={{ display: 'grid', gap: '12px', marginTop: '12px' }}>
                {overview.template_distribution.map(item => (
                  <div key={item.label}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '4px' }}>
                      <b>{item.label}</b>
                      <span>{item.count}</span>
                    </div>
                    <div style={{ height: '8px', background: 'var(--bg)', borderRadius: '999px', overflow: 'hidden' }}>
                      <div style={{ width: `${Math.round((item.count / maxTpl) * 100)}%`, height: '100%', background: 'var(--primary)', borderRadius: '999px' }}/>
                    </div>
                  </div>
                ))}
              </div>
            </section>

            <section className="panel settings-panel">
              <h2>Format & Status Governance</h2>
              <p>Platform aspect ratios and campaign readiness breakdown.</p>
              <div style={{ display: 'grid', gap: '12px', marginTop: '12px' }}>
                {overview.format_distribution.map(item => (
                  <div key={item.label}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '4px' }}>
                      <b>{item.label}</b>
                      <span>{item.count}</span>
                    </div>
                    <div style={{ height: '8px', background: 'var(--bg)', borderRadius: '999px', overflow: 'hidden' }}>
                      <div style={{ width: `${Math.round((item.count / maxFmt) * 100)}%`, height: '100%', background: '#10b981', borderRadius: '999px' }}/>
                    </div>
                  </div>
                ))}
                <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginTop: '8px' }}>
                  {overview.status_breakdown.map(s => (
                    <Badge key={s.label} tone={s.label === 'Ready' ? 'green' : 'orange'}>
                      {s.label}: {s.count}
                    </Badge>
                  ))}
                </div>
              </div>
            </section>
          </div>

          <section className="panel settings-panel" style={{ marginTop: '20px' }}>
            <h2>User Accounts & RBAC Management</h2>
            <p>Assign roles or remove tenant accounts.</p>
            <div style={{ overflowX: 'auto', marginTop: '12px' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
                <thead>
                  <tr style={{ textAlign: 'left', borderBottom: '1px solid var(--line)', color: 'var(--muted)' }}>
                    <th style={{ padding: '10px 8px' }}>Name</th>
                    <th style={{ padding: '10px 8px' }}>Email</th>
                    <th style={{ padding: '10px 8px' }}>Projects</th>
                    <th style={{ padding: '10px 8px' }}>Role (RBAC)</th>
                    <th style={{ padding: '10px 8px' }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {overview.users.map(u => (
                    <tr key={u.id} style={{ borderBottom: '1px solid var(--line)' }}>
                      <td style={{ padding: '10px 8px', fontWeight: 600 }}>{u.full_name}</td>
                      <td style={{ padding: '10px 8px', color: 'var(--muted)' }}>{u.email}</td>
                      <td style={{ padding: '10px 8px' }}>{u.project_count}</td>
                      <td style={{ padding: '10px 8px' }}>
                        <select
                          value={u.role}
                          onChange={(e) => handleRoleChange(u.id, e.target.value)}
                          disabled={u.id === authUser.id}
                          style={{ padding: '6px 8px', borderRadius: '8px', border: '1px solid var(--line)', fontSize: '12px' }}
                        >
                          <option value="Admin">Admin</option>
                          <option value="Marketing Manager">Marketing Manager</option>
                          <option value="Brand Strategist">Brand Strategist</option>
                          <option value="Designer">Designer</option>
                          <option value="Agency Owner">Agency Owner</option>
                        </select>
                      </td>
                      <td style={{ padding: '10px 8px' }}>
                        <Button
                          variant="secondary"
                          disabled={u.id === authUser.id}
                          onClick={() => handleDeleteUser(u.id, u.email)}
                        >
                          Remove
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </>
      )}

      {toastMsg && (
        <div className="toast" style={{ position: 'fixed', bottom: '24px', right: '24px', zIndex: 100 }}>
          <span><Icon name="check"/></span>
          <div><b>Admin Portal</b><p>{toastMsg}</p></div>
        </div>
      )}
    </div>
  )
}

export default function App() {
  const [screen, setScreen] = useState<Screen>('landing')
  const [menu, setMenu] = useState(false)
  const [projectSearchQuery, setProjectSearchQuery] = useState('')
  const [authToken, setAuthToken] = useState<string | null>(null)
  const [authUser, setAuthUser] = useState<AuthUserData | null>(null)
  const [authReady, setAuthReady] = useState(false)
  const [initialAuthMode, setInitialAuthMode] = useState<'login' | 'signup' | null>(null)

  // End-to-end Campaign State
  const [product, setProduct] = useState<ScrapedProductData>(defaultProduct)
  const [selectedImage, setSelectedImage] = useState<string>(productImage)
  const [copies, setCopies] = useState<AdCopyVariationData[]>(defaultCopies)
  const [selectedCopyIndex, setSelectedCopyIndex] = useState(0)
  const [templateId, setTemplateId] = useState('product_focus')
  const [format, setFormat] = useState('1080x1080')
  const [bannerResult, setBannerResult] = useState<BannerResponseData | null>(null)
  const [bannerLoading, setBannerLoading] = useState(false)
  const [bannerError, setBannerError] = useState<string | null>(null)

  // Persistent Project metadata
  const [currentProjectId, setCurrentProjectId] = useState<string | null>(null)
  const [currentProjectName, setCurrentProjectName] = useState<string>('Aura Pro Campaign')

  // Real Database Data
  const [stats, setStats] = useState<DashboardStatsData | null>(null)
  const [brandKit, setBrandKit] = useState<BrandKitData | null>(null)
  const [settings, setSettings] = useState<SettingsData | null>(null)
  const [notifications, setNotifications] = useState<NotificationData[]>([])

  // Hydrate from localStorage on initial client mount to eliminate refresh flash
  useEffect(() => {
    try {
      const cachedStats = localStorage.getItem('adcraft_stats')
      if (cachedStats) setStats(JSON.parse(cachedStats))
      const cachedSettings = localStorage.getItem('adcraft_settings')
      if (cachedSettings) setSettings(JSON.parse(cachedSettings))
      const cachedBrand = localStorage.getItem('adcraft_brand')
      if (cachedBrand) setBrandKit(JSON.parse(cachedBrand))
    } catch (e) {}
  }, [])

  const refreshAllData = async () => {
    try {
      const [s, bk, st, n] = await Promise.all([
        getDashboardStats(),
        getBrandKit(),
        getSettings(),
        getNotifications()
      ])
      if (s) {
        setStats(s)
        try { localStorage.setItem('adcraft_stats', JSON.stringify(s)) } catch {}
      }
      if (bk) {
        setBrandKit(bk)
        try { localStorage.setItem('adcraft_brand', JSON.stringify(bk)) } catch {}
      }
      if (st) {
        setSettings(st)
        try { localStorage.setItem('adcraft_settings', JSON.stringify(st)) } catch {}
      }
      if (n) setNotifications(n)
    } catch (e) {
      console.warn("Failed to load initial data", e)
    }
  }

  useEffect(() => {
    refreshAllData()

    const initAuthAndRoute = async () => {
      let validUser: AuthUserData | null = null
      try {
        const storedToken = localStorage.getItem(AUTH_TOKEN_KEY)
        const storedUserRaw = localStorage.getItem(AUTH_USER_KEY)
        if (storedToken && storedUserRaw) {
          setAuthToken(storedToken)
          setAuthUser(JSON.parse(storedUserRaw))
          const verified = await getCurrentUser(storedToken)
          if (verified) {
            validUser = verified
            setAuthUser(verified)
            localStorage.setItem(AUTH_USER_KEY, JSON.stringify(verified))
          } else {
            localStorage.removeItem(AUTH_TOKEN_KEY)
            localStorage.removeItem(AUTH_USER_KEY)
            setAuthToken(null)
            setAuthUser(null)
          }
        }
      } catch {
        setAuthToken(null)
        setAuthUser(null)
      } finally {
        setAuthReady(true)
      }

      // Respect query params from /landing route (e.g., ?screen=dashboard or ?screen=studio&template=bold_motion)
      try {
        const params = new URLSearchParams(window.location.search)
        const qScreen = params.get('screen') as Screen | null
        const qTemplate = params.get('template')
        const qAuth = params.get('auth') as 'login' | 'signup' | null

        if (qAuth === 'login' || qAuth === 'signup') {
          setInitialAuthMode(qAuth)
        }

        if (!validUser) {
          if (qScreen && qScreen !== 'landing') {
            setInitialAuthMode('login')
          }
          setScreen('landing')
          return
        }

        if (qTemplate) {
          setTemplateId(qTemplate)
          setScreen('studio')
          setTimeout(() => triggerBannerGeneration({ template_id: qTemplate }), 150)
        } else if (qScreen && ['dashboard', 'create', 'copies', 'studio', 'projects', 'templates', 'brand', 'billing', 'settings', 'landing'].includes(qScreen)) {
          setScreen(qScreen)
        }
      } catch {}
    }

    initAuthAndRoute()
  }, [])

  // Gate all workspace screens behind authentication
  useEffect(() => {
    if (authReady && !authUser && screen !== 'landing') {
      setInitialAuthMode('login')
      setScreen('landing')
    }
  }, [authReady, authUser, screen])

  const handleAuthSuccess = async (
    res: AuthResponseData,
    redirectTarget: 'dashboard' | 'create' | { template: string } = 'dashboard'
  ) => {
    setAuthToken(res.token)
    setAuthUser(res.user)
    setInitialAuthMode(null)
    try {
      localStorage.setItem(AUTH_TOKEN_KEY, res.token)
      localStorage.setItem(AUTH_USER_KEY, JSON.stringify(res.user))
    } catch {}
    await refreshAllData()

    if (typeof redirectTarget === 'object' && redirectTarget.template) {
      setTemplateId(redirectTarget.template)
      setScreen('studio')
      triggerBannerGeneration({ template_id: redirectTarget.template })
    } else if (redirectTarget === 'create') {
      if (settings?.default_format) setFormat(settings.default_format)
      if (settings?.default_template) setTemplateId(settings.default_template)
      setScreen('create')
    } else {
      setScreen('dashboard')
    }
  }

  const handleLogout = async () => {
    await logoutAccount(authToken)
    setAuthToken(null)
    setAuthUser(null)
    setInitialAuthMode(null)
    try {
      localStorage.removeItem(AUTH_TOKEN_KEY)
      localStorage.removeItem(AUTH_USER_KEY)
    } catch {}
    setScreen('landing')
  }

  const [hiddenLayers, setHiddenLayers] = useState<string[]>([])
  const [customColors, setCustomColors] = useState<string[]>([])

  const triggerBannerGeneration = async (opts?: BannerGenerateOptions) => {
    setBannerLoading(true)
    setBannerError(null)

    const targetTemplate = opts?.template_id || templateId
    if (opts?.template_id && opts.template_id !== templateId) {
      setTemplateId(opts.template_id)
    }

    const targetFormat = opts?.format || format
    if (opts?.format && opts.format !== format) {
      setFormat(opts.format)
    }

    if (opts?.image && opts.image !== selectedImage) {
      setSelectedImage(opts.image)
    }

    if (opts?.hidden_layers !== undefined) {
      setHiddenLayers(opts.hidden_layers)
    }

    if (opts?.custom_colors !== undefined) {
      setCustomColors(opts.custom_colors)
    }

    const selectedCopy = copies[selectedCopyIndex] || copies[0] || defaultCopies[0]
    const targetHeadline = opts?.headline !== undefined ? opts.headline : selectedCopy.headline
    const targetCta = opts?.cta !== undefined ? opts.cta : (selectedCopy.cta || brandKit?.default_cta || 'Shop Now')
    const targetBody = opts?.body !== undefined ? opts.body : selectedCopy.body
    const targetPrice = opts?.price !== undefined ? opts.price : product.price
    const targetHiddenLayers = opts?.hidden_layers !== undefined ? opts.hidden_layers : hiddenLayers
    const targetColors = opts?.custom_colors !== undefined ? opts.custom_colors : (customColors.length > 0 ? customColors : [])
    const primaryImg = opts?.image || selectedImage || (product.product_images && product.product_images.length > 0 ? product.product_images[0] : productImage)
    const resolvedBrand = (product.brand && product.brand.toLowerCase() !== 'no brand' ? product.brand : '') || (brandKit?.brand_name && brandKit.brand_name.toLowerCase() !== 'no brand' ? brandKit.brand_name : '')

    // Accurate format normalization
    let normalizedFormat = '1080x1080'
    if (targetFormat.includes('1080x1920') || targetFormat.includes('9:16') || targetFormat === '1080x1920') {
      normalizedFormat = '1080x1920'
    } else if (targetFormat.includes('1080x1350') || targetFormat.includes('4:5') || targetFormat === '1080x1350') {
      normalizedFormat = '1080x1350'
    } else if (targetFormat.includes('1200x630') || targetFormat.includes('1.91:1') || targetFormat === '1200x630') {
      normalizedFormat = '1200x630'
    }

    try {
      const res = await generateBanner({
        product_name: product.product_name,
        product_description: product.product_description,
        product_image: primaryImg,
        headline: targetHeadline,
        body: targetBody,
        cta: targetCta,
        price: targetPrice,
        brand: resolvedBrand,
        template_id: targetTemplate,
        format: normalizedFormat,
        logo_url: brandKit?.logo_url,
        headline_font: brandKit?.headline_font,
        body_font: brandKit?.body_font,
        custom_colors: targetColors,
        hidden_layers: targetHiddenLayers
      })
      setBannerResult(res)
      refreshAllData()
    } catch (err: any) {
      console.error('[Banner Generation Error]', err)
      setBannerError(err.message || 'Generation failed. Click retry.')
    } finally {
      setBannerLoading(false)
    }
  }

  // Open existing project from My Projects or Recent Projects
  const handleOpenProject = (proj: ProjectData) => {
    setCurrentProjectId(proj.id)
    setCurrentProjectName(proj.name)
    setProduct({
      product_url: proj.product_url,
      product_name: proj.product_name,
      brand: proj.brand,
      price: proj.price,
      product_description: proj.product_description,
      product_features: proj.product_features,
      product_images: proj.product_images,
      target_audience: proj.target_audience,
      scrape_status: 'success'
    })
    setSelectedImage(proj.selected_image || proj.product_images?.[0] || productImage)
    if (proj.generated_copies && proj.generated_copies.length > 0) {
      setCopies(proj.generated_copies)
    }
    setSelectedCopyIndex(proj.selected_copy_index || 0)
    const projFmt = proj.selected_format || '1080x1080'
    setTemplateId(proj.selected_template_id || 'product_focus')
    setFormat(projFmt)
    const dimMap: Record<string, { width: number; height: number; aspect_ratio: string }> = {
      '1080x1080': { width: 1080, height: 1080, aspect_ratio: '1:1' },
      '1080x1920': { width: 1080, height: 1920, aspect_ratio: '9:16' },
      '1080x1350': { width: 1080, height: 1350, aspect_ratio: '4:5' },
      '1200x630': { width: 1200, height: 630, aspect_ratio: '1.91:1' }
    }
    const dim = dimMap[projFmt] || dimMap['1080x1080']
    if (proj.banner_base64 || proj.banner_url) {
      setBannerResult({
        success: true,
        banner_id: proj.banner_id || 'banner_restored',
        image_url: proj.banner_url,
        image_base64: proj.banner_base64,
        template_id: proj.selected_template_id,
        dimensions: dim,
        metadata: {
          banner_id: proj.banner_id,
          template_id: proj.selected_template_id,
          format: projFmt,
          width: dim.width,
          height: dim.height,
          aspect_ratio: dim.aspect_ratio,
          file_format: 'PNG',
          file_size_bytes: 1024,
          created_at: proj.updated_at
        },
        generation_status: 'completed'
      })
    } else {
      setBannerResult(null)
    }
    setScreen('studio')
  }

  // Select template from Templates page or Landing Page and jump to Studio
  const handleSelectTemplateFromLibrary = (tId: string) => {
    setTemplateId(tId)
    setScreen('studio')
    triggerBannerGeneration({ template_id: tId })
  }

  const campaignProps: CampaignContextProps = {
    product,
    setProduct,
    selectedImage,
    setSelectedImage,
    copies,
    setCopies,
    selectedCopyIndex,
    setSelectedCopyIndex,
    templateId,
    setTemplateId,
    format,
    setFormat,
    bannerResult,
    setBannerResult,
    triggerBannerGeneration,
    bannerLoading,
    bannerError,
    currentProjectId,
    setCurrentProjectId,
    currentProjectName,
    setCurrentProjectName,
    hiddenLayers,
    setHiddenLayers,
    customColors,
    setCustomColors,
    brandKit,
    settings
  }

  const title = useMemo(() => {
    if (screen === 'admin') return 'Admin Workstation'
    return navItems.find(x => x.id === screen)?.label || (screen === 'copies' ? 'Ad Copy Generator' : 'Banner Studio')
  }, [screen])

  if (screen === 'landing' || !authUser) {
    return (
      <LandingPage
        authUser={authUser}
        initialAuthMode={initialAuthMode}
        onAuthSuccess={handleAuthSuccess}
        onLogout={handleLogout}
        onStartGenerator={() => {
          if (settings?.default_format) setFormat(settings.default_format)
          if (settings?.default_template) setTemplateId(settings.default_template)
          setScreen('create')
        }}
        onOpenDashboard={() => setScreen('dashboard')}
        onSelectTemplate={handleSelectTemplateFromLibrary}
      />
    )
  }

  if (screen === 'studio') {
    return <Studio setScreen={setScreen} campaign={campaignProps} onProjectSaved={refreshAllData}/>
  }

  return (
    <div className="app-shell">
      <Sidebar
        screen={screen}
        setScreen={setScreen}
        open={menu}
        close={() => setMenu(false)}
        stats={stats}
        settings={settings}
        authUser={authUser}
        onLogout={handleLogout}
      />
      {menu && <div className="mobile-scrim" onClick={() => setMenu(false)}/>}
      <div className="main-shell">
        <Topbar
          title={title}
          openMenu={() => setMenu(true)}
          setScreen={setScreen}
          notifications={notifications}
          onRefreshNotifications={refreshAllData}
          onSearchSelect={(q) => {
            setProjectSearchQuery(q)
            setScreen('projects')
          }}
          onLogout={handleLogout}
        />
        <main>
          {screen === 'dashboard' && (
            <Dashboard
              setScreen={setScreen}
              stats={stats}
              settings={settings}
              onOpenProject={handleOpenProject}
            />
          )}
          {screen === 'create' && <CreateAd setScreen={setScreen} campaign={campaignProps}/>}
          {screen === 'copies' && <CopyGenerator setScreen={setScreen} campaign={campaignProps}/>}
          {screen === 'projects' && (
            <Projects
              setScreen={setScreen}
              onOpenProject={handleOpenProject}
              initialSearch={projectSearchQuery}
              onProjectsChanged={refreshAllData}
            />
          )}
          {screen === 'templates' && (
            <Templates
              setScreen={setScreen}
              onSelectTemplate={handleSelectTemplateFromLibrary}
            />
          )}
          {screen === 'billing' && <Billing onRefreshAll={refreshAllData}/>}
          {screen === 'admin' && <AdminPortal authUser={authUser} setScreen={setScreen}/>}
          {screen === 'settings' && (
            <Settings
              key="settings"
              brand={false}
              brandKit={brandKit}
              settings={settings}
              onRefreshBrandKit={refreshAllData}
              onRefreshSettings={refreshAllData}
            />
          )}
          {screen === 'brand' && (
            <Settings
              key="brand"
              brand={true}
              brandKit={brandKit}
              settings={settings}
              onRefreshBrandKit={refreshAllData}
              onRefreshSettings={refreshAllData}
              onApplyBrandInStudio={(brandColors) => {
                setCustomColors(brandColors)
                setScreen('studio')
                triggerBannerGeneration({ custom_colors: brandColors })
              }}
            />
          )}
        </main>
      </div>
    </div>
  )
}

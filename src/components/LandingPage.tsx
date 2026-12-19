'use client'

import React, { useState, useRef, useEffect } from 'react'

interface LandingPageProps {
  onStartGenerator: () => void
  onOpenDashboard?: () => void
  onSelectTemplate?: (templateId: string) => void
}

const VIBRANT_PALETTE = [
  '#EF4444', '#F97316', '#F59E0B', '#10B981', '#06B6D4',
  '#3B82F6', '#6366F1', '#8B5CF6', '#EC4899', '#F43F5E',
  '#14B8A6', '#84CC16', '#D946EF', '#2563EB'
]

function GiggleLetter({
  char,
  totalIndex
}: {
  char: string
  totalIndex: number
}) {
  const [activeColor, setActiveColor] = useState<string | null>(null)
  const [isGiggling, setIsGiggling] = useState(false)
  const timerRef = useRef<NodeJS.Timeout | null>(null)

  const handleMouseEnter = () => {
    if (char === ' ') return
    if (timerRef.current) {
      clearTimeout(timerRef.current)
      timerRef.current = null
    }

    const color = VIBRANT_PALETTE[totalIndex % VIBRANT_PALETTE.length]
    setActiveColor(color)
    setIsGiggling(true)
  }

  const handleMouseLeave = () => {
    if (char === ' ') return
    // Stop giggling immediately when cursor leaves
    setIsGiggling(false)

    // Keep color for 2 seconds after hover, then normalize
    if (timerRef.current) clearTimeout(timerRef.current)
    timerRef.current = setTimeout(() => {
      setActiveColor(null)
      timerRef.current = null
    }, 2000)
  }

  useEffect(() => {
    return () => {
      if (timerRef.current) clearTimeout(timerRef.current)
    }
  }, [])

  if (char === ' ') {
    return <span className="giggle-space">&nbsp;</span>
  }

  return (
    <span
      className={`giggle-char ${isGiggling ? 'giggling' : ''}`}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
      onTouchStart={handleMouseEnter}
      onTouchEnd={handleMouseLeave}
      style={{
        color: activeColor || undefined,
        textShadow: activeColor ? `0 14px 36px ${activeColor}55` : undefined
      }}
    >
      {char}
    </span>
  )
}

const COOLORS_FEATURE_CARDS = [
  {
    title: 'Product Scraper',
    desc: 'Extract high-resolution product photography, live pricing, specifications, and key benefit bullets from any URL in 1 click.',
    cta: 'LAUNCH THE SCRAPER',
    bg: '#E0F2FE',
    textColor: '#0369A1',
    headingColor: '#0284C7'
  },
  {
    title: 'AI Copy Generator',
    desc: 'Generate 10 proven marketing copy angles: Problem–Solution, Social Proof, FOMO, and Benefit-driven hooks powered by Gemini.',
    cta: 'EXPLORE 10 COPY ANGLES',
    bg: '#EDE9FE',
    textColor: '#6D28D9',
    headingColor: '#7C3AED'
  },
  {
    title: 'Banner Engine',
    desc: 'Programmatically composite production-ready social banners with customizable typography, contrast glows, and CTA buttons.',
    cta: 'VIEW BANNER TEMPLATES',
    bg: '#FCE7F3',
    textColor: '#BE185D',
    headingColor: '#DB2777'
  },
  {
    title: 'Multi-Platform',
    desc: 'Instant auto-formatting for Instagram Square (1080×1080), TikTok & Stories (1080×1920), and Facebook Feed (1200×630).',
    cta: 'CHECK DIMENSIONS',
    bg: '#FFEDD5',
    textColor: '#C2410C',
    headingColor: '#EA580C'
  },
  {
    title: 'Layer Studio',
    desc: 'Toggle headline, hero product, CTA button, and backdrop glow in real time. Adjust swatches and preview live with zero lag.',
    cta: 'OPEN THE STUDIO',
    bg: '#D1FAE5',
    textColor: '#047857',
    headingColor: '#059669'
  },
  {
    title: 'Saved Projects',
    desc: 'Organize campaigns, track lifetime ad generation analytics, record downloads, and export lossless assets on demand.',
    cta: 'BROWSE MY PROJECTS',
    bg: '#FEF3C7',
    textColor: '#B45309',
    headingColor: '#D97706'
  }
]

const TEMPLATE_SHOWCASE = [
  {
    id: 'product_focus',
    name: 'Product Focus',
    category: 'Electronics & Hardware',
    desc: 'Floating spotlight hero with concentric radar rings, dot-grid backdrop, feature chip, and glassmorphic dock.',
    badge: 'Popular',
    ratio: '1:1 Square'
  },
  {
    id: 'promotional',
    name: 'Promotional Offer',
    category: 'E-commerce & Flash Sales',
    desc: 'High-energy diagonal poster with top ticker ribbon, tilted sticker card, and starburst price seal.',
    badge: 'High Conversion',
    ratio: '1:1 Square'
  },
  {
    id: 'modern_social',
    name: 'Modern Social',
    category: 'Lifestyle & D2C',
    desc: 'Modular neo-brutalist bento grid featuring a vibrant lime headline tile, rating badge, and bold action bar.',
    badge: 'Trending',
    ratio: '9:16 Story'
  },
  {
    id: 'minimal_chic',
    name: 'Minimalist Chic',
    category: 'Fashion & Luxury',
    desc: 'Luxury magazine editorial with double hairline border, corner ticks, Georgia serif copy, and arched window.',
    badge: 'Premium',
    ratio: '1:1 Square'
  },
  {
    id: 'bold_motion',
    name: 'Bold Movement',
    category: 'Sports & Activewear',
    desc: 'High-octane athletic layout with ghost watermark type, angled speed slashes, and razor-sharp skewed CTA.',
    badge: 'Dynamic',
    ratio: '1.91:1 Feed'
  },
  {
    id: 'fresh_gourmet',
    name: 'Fresh Gourmet',
    category: 'Food, Beverage & Wellness',
    desc: 'Artisan organic poster with warm parchment card, circular medallion photo, and dashed golden halo ring.',
    badge: 'Artisan',
    ratio: '1:1 Square'
  }
]

export default function LandingPage({
  onStartGenerator,
  onOpenDashboard,
  onSelectTemplate
}: LandingPageProps) {
  const line1 = "Make something"
  const line2 = "adcraftful!"

  return (
    <div className="landing-root">
      {/* 1. COOLORS-STYLE TOP NAVIGATION */}
      <header className="landing-nav">
        <div className="landing-nav-inner">
          <div className="landing-brand" onClick={onOpenDashboard} style={{ cursor: 'pointer' }}>
            <img src="/logo.png" alt="AdCraft AI" className="landing-logo-img" />
          </div>

          <nav className="landing-nav-links">
            <a href="#generator">Generator</a>
            <a href="#how-it-works">How It Works</a>
            <a href="#features">Features</a>
            <a href="#templates">Templates</a>
            <a href="#academic">FYP & Research</a>
          </nav>

          <div className="landing-nav-actions">
            <div className="academic-mini-pill" title="Final Year Project · PTUT & ASTC">
              <span className="pill-dot" />
              <span>PTUT & ASTC FYP</span>
            </div>

            {onOpenDashboard && (
              <button className="landing-btn-secondary" onClick={onOpenDashboard}>
                Dashboard
              </button>
            )}

            <button className="landing-btn-primary" onClick={onStartGenerator}>
              <span>Start the Generator!</span>
            </button>
          </div>
        </div>
      </header>

      {/* 2. HERO SECTION */}
      <section className="landing-hero" id="generator">
        <div className="landing-hero-badge">
          <span className="badge-sparkle">✦</span>
          <span>Final Year Project 2026 · Punjab Tianjin University of Technology (PTUT)</span>
          <span className="badge-arrow">→</span>
        </div>

        <h1 className="landing-hero-title">
          The super fast <span className="gradient-text">ad copy & banner</span> generator!
        </h1>

        <p className="landing-hero-sub">
          Turn any product URL into multi-variant social media advertising copy and production-ready banner graphics in seconds. Powered by Gemini AI and Python FastAPI.
        </p>

        <div className="landing-hero-ctas">
          <button className="landing-cta-primary" onClick={onStartGenerator}>
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <path d="m12 3-1.2 3.3L7.5 7.5l3.3 1.2L12 12l1.2-3.3 3.3-1.2-3.3-1.2L12 3Z"/>
              <path d="m19 14-.8 2.2L16 17l2.2.8L19 20l.8-2.2L22 17l-2.2-.8L19 14Z"/>
              <path d="m5 14-.8 2.2L2 17l2.2.8L5 20l.8-2.2L8 17l-2.2-.8L5 14Z"/>
            </svg>
            <span>Start the Generator!</span>
          </button>

          <a href="#templates" className="landing-cta-secondary">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <rect x="3" y="3" width="18" height="18" rx="2"/>
              <path d="M3 9h18M9 21V9"/>
            </svg>
            <span>Explore 6 Templates</span>
          </a>
        </div>

        {/* 3. COOLORS-STYLE "MAKE SOMETHING ADCRAFTFUL!" GIGGLE SECTION */}
        <div className="coolors-giggle-showcase-box">
          <div className="giggle-interactive-text" title="Hover over any letter to colorize and giggle!">
            <div className="giggle-line">
              {line1.split('').map((ch, idx) => (
                <GiggleLetter key={`l1-${idx}`} char={ch} totalIndex={idx} />
              ))}
            </div>
            <div className="giggle-line adcraft-line">
              {line2.split('').map((ch, idx) => (
                <GiggleLetter key={`l2-${idx}`} char={ch} totalIndex={line1.length + idx} />
              ))}
            </div>
          </div>

          
        </div>
      </section>

      {/* 4. INSTITUTIONAL & ACADEMIC COLLABORATION BAR (PTUT & ASTC) */}
      <section className="academic-partner-strip" id="academic">
        <div className="strip-container">
          <div className="strip-header">
            <span className="strip-label">ACADEMIC & INDUSTRY RESEARCH COLLABORATION</span>
            <h3>Supervised Final Year Project (FYP) · Term 2026</h3>
          </div>

          <div className="institutions-grid">
            {/* Institution 1: PTUT */}
            <div className="institution-card">
              <div className="inst-logo-badge">
                <img src="/ptut-logo.png" alt="Punjab Tianjin University of Technology" />
              </div>
              <div className="inst-info">
                <h4>Punjab Tianjin University of Technology (PTUT)</h4>
                <p>Degree Final Year Project · Department of Software & Computer Engineering Technology</p>
                <div className="inst-tags">
                  <span>Higher Education</span>
                  <span>AI Applied Research</span>
                  <span>Supervised FYP</span>
                </div>
              </div>
            </div>

            {/* Institution 2: ASTC */}
            <div className="institution-card">
              <div className="inst-logo-badge">
                <img src="/astc-logo.png" alt="Academic Support & Training Center" />
              </div>
              <div className="inst-info">
                <h4>Academic Support & Training Center (ASTC)</h4>
                <p>Academic skill training & technology education partner</p>
                <div className="inst-tags">
                  <span>Skill Center</span>
                  <span>Technology Lab</span>
                  <span>Industry Collaboration</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 5. HOW IT WORKS SECTION (COOLORS 4-STEP PIPELINE) */}
      <section className="landing-section" id="how-it-works">
        <div className="section-head">
          <span className="section-pill">HOW IT WORKS</span>
          <h2>Generate ad campaigns in 4 simple steps</h2>
          <p>From raw e-commerce product link to multi-channel social campaign in under 15 seconds.</p>
        </div>

        <div className="steps-container">
          <div className="step-card">
            <div className="step-number">01</div>
            <div className="step-icon-box">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/>
                <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>
              </svg>
            </div>
            <h3>Input Product URL</h3>
            <p>Paste any product URL. The automated Puppeteer scraper extracts high-res photography, pricing, titles, and key benefit bullets.</p>
          </div>

          <div className="step-card">
            <div className="step-number">02</div>
            <div className="step-icon-box">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="m12 3-1.2 3.3L7.5 7.5l3.3 1.2L12 12l1.2-3.3 3.3-1.2-3.3-1.2L12 3Z"/>
                <path d="m19 14-.8 2.2L16 17l2.2.8L19 20l.8-2.2L22 17l-2.2-.8L19 14Z"/>
              </svg>
            </div>
            <h3>AI Generates 10 Copy Angles</h3>
            <p>Gemini AI applies 10 proven copywriting frameworks: Problem–Solution, Social Proof, FOMO, Benefits, and Direct Response.</p>
          </div>

          <div className="step-card">
            <div className="step-number">03</div>
            <div className="step-icon-box">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <rect x="3" y="3" width="18" height="18" rx="2"/>
                <path d="M3 9h18M9 21V9"/>
              </svg>
            </div>
            <h3>Automated Banner Engine</h3>
            <p>Python Pillow engine composites high-converting banner graphics with tailored typography, contrast glows, CTA buttons, and pricing tags.</p>
          </div>

          <div className="step-card">
            <div className="step-number">04</div>
            <div className="step-icon-box">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                <polyline points="7 10 12 15 17 10"/>
                <line x1="12" y1="15" x2="12" y2="3"/>
              </svg>
            </div>
            <h3>Live Studio & Export</h3>
            <p>Fine-tune in our live studio: toggle layers, switch aspect ratios (1080×1080, 1080×1920), and export lossless production assets.</p>
          </div>
        </div>
      </section>

      {/* 6. COOLORS-STYLE FEATURE GRID */}
      <section className="landing-section bg-soft" id="features">
        <div className="section-head">
          <span className="section-pill">POWERFUL CAPABILITIES</span>
          <h2>Everything you need for multi-variant ads</h2>
          <p>Engineered to deliver enterprise-grade advertising creative automation.</p>
        </div>

        <div className="coolors-features-grid">
          {COOLORS_FEATURE_CARDS.map((card, idx) => (
            <div
              className="coolors-feature-card"
              key={card.title}
              style={{
                backgroundColor: card.bg,
                color: card.textColor
              }}
              onClick={() => {
                if (idx === 2 && onSelectTemplate) onSelectTemplate('product_focus')
                else if (idx >= 4 && onOpenDashboard) onOpenDashboard()
                else onStartGenerator()
              }}
            >
              <h3 style={{ color: card.headingColor }}>{card.title}</h3>
              <p style={{ color: card.textColor }}>{card.desc}</p>
              <div className="coolors-feature-cta" style={{ color: card.headingColor }}>
                <span>{card.cta}</span>
                <span className="cta-arrow">→</span>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* 7. TEMPLATE CATALOG SHOWCASE */}
      <section className="landing-section" id="templates">
        <div className="section-head">
          <span className="section-pill">TEMPLATES</span>
          <h2>Curated templates for every marketing goal</h2>
          <p>Select any template and start generating multi-variant creatives immediately.</p>
        </div>

        <div className="template-showcase-grid">
          {TEMPLATE_SHOWCASE.map((t) => (
            <div className="template-card-preview" key={t.id}>
              <div className="template-card-head">
                <span className="template-badge">{t.badge}</span>
                <span className="template-ratio">{t.ratio}</span>
              </div>
              <div className="template-visual-thumb">
                <img
                  src={`/templates/${t.id}.png`}
                  alt={`${t.name} template preview`}
                  className="template-thumb-img"
                />
              </div>
              <div className="template-card-body">
                <h4>{t.name}</h4>
                <small>{t.category}</small>
                <p>{t.desc}</p>
                <button
                  className="template-select-cta"
                  onClick={() => {
                    if (onSelectTemplate) onSelectTemplate(t.id)
                    else onStartGenerator()
                  }}
                >
                  Use Template →
                </button>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* 8. COOLORS-STYLE BIG CLOSING CTA */}
      <section className="landing-closing-cta">
        <div className="closing-cta-box">
          <div className="closing-content">
            <span className="closing-pill">GET STARTED TODAY</span>
            <h2>Ready to turn your product into scroll-stopping social ads?</h2>
            <p>
              Join the new generation of automated advertising. Generate 10 copy angles and social banners in seconds.
            </p>
            <div className="closing-actions">
              <button className="landing-cta-primary large" onClick={onStartGenerator}>
                <span>Start the Generator — It&apos;s Free!</span>
              </button>
              {onOpenDashboard && (
                <button className="landing-cta-secondary large" onClick={onOpenDashboard}>
                  <span>Explore Workspace</span>
                </button>
              )}
            </div>
            <div className="closing-credits">
              <span>Developed as a Final Year Project at <b>Punjab Tianjin University of Technology (PTUT)</b> in collaboration with <b>Academic Support & Training Center (ASTC)</b>.</span>
            </div>
          </div>
        </div>
      </section>

      {/* 9. COOLORS-STYLE FOOTER */}
      <footer className="landing-footer">
        <div className="footer-inner">
          <div className="footer-col brand-col">
            <img src="/logo.png" alt="AdCraft AI" className="footer-logo-img" />
            <p>The super fast ad copy & banner generator for modern creators, e-commerce brands, and marketing teams.</p>
            <div className="footer-partner-logos">
              <div className="footer-logo-wrap" title="Punjab Tianjin University of Technology">
                <img src="/ptut-logo.png" alt="PTUT" />
              </div>
              <div className="footer-logo-wrap" title="Academic Support & Training Center">
                <img src="/astc-logo.png" alt="ASTC" />
              </div>
            </div>
          </div>

          <div className="footer-col">
            <h4>Generator</h4>
            <a href="#generator" onClick={onStartGenerator}>Launch Generator</a>
            <a href="#templates">Browse Templates</a>
            <a href="#how-it-works">How It Works</a>
            <a href="#features">Features</a>
          </div>

          <div className="footer-col">
            <h4>Frameworks</h4>
            <span>Problem–Solution (PAS)</span>
            <span>AIDA Advertising Model</span>
            <span>Social Proof & Authority</span>
            <span>FOMO & Urgency</span>
            <span>Direct Response</span>
          </div>

          <div className="footer-col">
            <h4>Academic FYP</h4>
            <span>Dept. of Software & Computer Eng. Tech.</span>
            <span>Academic Support & Training Center (ASTC)</span>
            <span>Supervisor: Project Committee</span>
            <span>Term: 2026 Academic Year</span>
            <span>Tech Stack: Next.js + FastAPI</span>
          </div>
        </div>

        <div className="footer-bottom">
          <p>© 2026 AdCraft AI. Final Year Project · Punjab Tianjin University of Technology (PTUT) & ASTC. All rights reserved.</p>
        </div>
      </footer>
    </div>
  )
}

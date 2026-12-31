import type { NextConfig } from 'next'

const BACKEND_ORIGIN = (
  process.env.BACKEND_URL ||
  (process.env.NODE_ENV === 'development'
    ? 'http://127.0.0.1:8000'
    : 'https://adcraft-eight-steel.vercel.app')
).replace(/\/+$/, '')

const nextConfig: NextConfig = {
  images: {
    unoptimized: true,
    remotePatterns: [
      {
        protocol: 'https',
        hostname: 'images.unsplash.com',
      },
    ],
  },
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: `${BACKEND_ORIGIN}/api/:path*`,
      },
      {
        source: '/static/:path*',
        destination: `${BACKEND_ORIGIN}/static/:path*`,
      },
    ]
  },
}

export default nextConfig

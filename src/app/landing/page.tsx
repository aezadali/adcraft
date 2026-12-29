'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import LandingPage from '@/components/LandingPage'
import {
  AUTH_TOKEN_KEY,
  AUTH_USER_KEY,
  AuthResponseData,
  AuthUserData,
  getCurrentUser,
  logoutAccount
} from '@/lib/api'

export default function LandingRoute() {
  const router = useRouter()
  const [authUser, setAuthUser] = useState<AuthUserData | null>(null)
  const [authToken, setAuthToken] = useState<string | null>(null)

  useEffect(() => {
    const check = async () => {
      try {
        const tok = localStorage.getItem(AUTH_TOKEN_KEY)
        if (!tok) return
        const user = await getCurrentUser(tok)
        if (user) {
          setAuthToken(tok)
          setAuthUser(user)
        } else {
          localStorage.removeItem(AUTH_TOKEN_KEY)
          localStorage.removeItem(AUTH_USER_KEY)
        }
      } catch {}
    }
    check()
  }, [])

  const handleAuthSuccess = (
    res: AuthResponseData,
    redirectTarget: 'dashboard' | 'create' | { template: string } = 'dashboard'
  ) => {
    try {
      localStorage.setItem(AUTH_TOKEN_KEY, res.token)
      localStorage.setItem(AUTH_USER_KEY, JSON.stringify(res.user))
    } catch {}
    setAuthToken(res.token)
    setAuthUser(res.user)
    if (typeof redirectTarget === 'object' && redirectTarget.template) {
      router.push(`/?screen=studio&template=${encodeURIComponent(redirectTarget.template)}`)
    } else if (redirectTarget === 'create') {
      router.push('/?screen=create')
    } else {
      router.push('/?screen=dashboard')
    }
  }

  const handleLogout = async () => {
    await logoutAccount(authToken)
    try {
      localStorage.removeItem(AUTH_TOKEN_KEY)
      localStorage.removeItem(AUTH_USER_KEY)
    } catch {}
    setAuthToken(null)
    setAuthUser(null)
  }

  return (
    <LandingPage
      authUser={authUser}
      onAuthSuccess={handleAuthSuccess}
      onLogout={handleLogout}
      onStartGenerator={() => router.push('/?screen=create')}
      onOpenDashboard={() => router.push('/?screen=dashboard')}
      onSelectTemplate={(templateId) => router.push(`/?screen=studio&template=${encodeURIComponent(templateId)}`)}
    />
  )
}

'use client'

import { useRouter } from 'next/navigation'
import LandingPage from '@/components/LandingPage'

export default function LandingRoute() {
  const router = useRouter()

  const handleStartGenerator = () => {
    router.push('/?screen=create')
  }

  const handleOpenDashboard = () => {
    router.push('/?screen=dashboard')
  }

  const handleSelectTemplate = (templateId: string) => {
    router.push(`/?screen=studio&template=${encodeURIComponent(templateId)}`)
  }

  return (
    <LandingPage
      onStartGenerator={handleStartGenerator}
      onOpenDashboard={handleOpenDashboard}
      onSelectTemplate={handleSelectTemplate}
    />
  )
}

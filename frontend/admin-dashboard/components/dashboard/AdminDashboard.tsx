'use client'

import { useState } from 'react'
import { Sidebar } from './Sidebar'
import { DashboardOverview } from './DashboardOverview'
import { UserManagement } from './UserManagement'
import { DocumentManagement } from './DocumentManagement'
import { SystemMonitoring } from './SystemMonitoring'
import { AuditLogs } from './AuditLogs'
import { InteractionHistory } from './InteractionHistory'

export type AdminView = 'overview' | 'users' | 'documents' | 'monitoring' | 'audit' | 'interactions'

export function AdminDashboard() {
  const [currentView, setCurrentView] = useState<AdminView>('overview')

  const renderCurrentView = () => {
    switch (currentView) {
      case 'overview':
        return <DashboardOverview />
      case 'users':
        return <UserManagement />
      case 'documents':
        return <DocumentManagement />
      case 'monitoring':
        return <SystemMonitoring />
      case 'audit':
        return <AuditLogs />
      case 'interactions':
        return <InteractionHistory />
      default:
        return <DashboardOverview />
    }
  }

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar currentView={currentView} onViewChange={setCurrentView} />
      <div className="flex-1 flex flex-col overflow-hidden">
        <main className="flex-1 overflow-x-hidden overflow-y-auto bg-gray-100">
          <div className="container mx-auto px-6 py-8">
            {renderCurrentView()}
          </div>
        </main>
      </div>
    </div>
  )
}
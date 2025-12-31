'use client'

import { useAuth } from '@/components/auth/AuthProvider'
import { AdminView } from './AdminDashboard'
import {
  HomeIcon,
  UsersIcon,
  DocumentTextIcon,
  ChartBarIcon,
  ClipboardDocumentListIcon,
  ChatBubbleLeftRightIcon,
  ArrowRightOnRectangleIcon,
} from '@heroicons/react/24/outline'

interface SidebarProps {
  currentView: AdminView
  onViewChange: (view: AdminView) => void
}

const navigation = [
  { name: 'Overview', view: 'overview' as AdminView, icon: HomeIcon },
  { name: 'User Management', view: 'users' as AdminView, icon: UsersIcon },
  { name: 'Documents', view: 'documents' as AdminView, icon: DocumentTextIcon },
  { name: 'System Monitoring', view: 'monitoring' as AdminView, icon: ChartBarIcon },
  { name: 'Audit Logs', view: 'audit' as AdminView, icon: ClipboardDocumentListIcon },
  { name: 'Interactions', view: 'interactions' as AdminView, icon: ChatBubbleLeftRightIcon },
]

export function Sidebar({ currentView, onViewChange }: SidebarProps) {
  const { user, signOut } = useAuth()

  const handleSignOut = async () => {
    await signOut()
  }

  return (
    <div className="flex flex-col w-64 bg-white shadow-lg">
      {/* Logo and Title */}
      <div className="flex items-center justify-center h-16 px-4 bg-primary-600">
        <h1 className="text-xl font-bold text-white">Admin Dashboard</h1>
      </div>

      {/* User Info */}
      <div className="px-4 py-4 border-b border-gray-200">
        <div className="flex items-center">
          <div className="flex-shrink-0">
            <div className="h-8 w-8 rounded-full bg-primary-100 flex items-center justify-center">
              <span className="text-sm font-medium text-primary-600">
                {(user as any)?.attributes?.given_name?.[0] || user?.username?.[0] || 'A'}
              </span>
            </div>
          </div>
          <div className="ml-3">
            <p className="text-sm font-medium text-gray-900">
              {(user as any)?.attributes?.given_name || user?.username || 'Admin'}
            </p>
            <p className="text-xs text-gray-500">Administrator</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-2 py-4 space-y-1">
        {navigation.map((item) => {
          const isActive = currentView === item.view
          return (
            <button
              key={item.name}
              onClick={() => onViewChange(item.view)}
              className={`
                group flex items-center w-full px-2 py-2 text-sm font-medium rounded-md transition-colors
                ${isActive
                  ? 'bg-primary-100 text-primary-900'
                  : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                }
              `}
            >
              <item.icon
                className={`
                  mr-3 flex-shrink-0 h-5 w-5 transition-colors
                  ${isActive ? 'text-primary-500' : 'text-gray-400 group-hover:text-gray-500'}
                `}
                aria-hidden="true"
              />
              {item.name}
            </button>
          )
        })}
      </nav>

      {/* Sign Out */}
      <div className="px-2 py-4 border-t border-gray-200">
        <button
          onClick={handleSignOut}
          className="group flex items-center w-full px-2 py-2 text-sm font-medium text-gray-600 rounded-md hover:bg-gray-50 hover:text-gray-900 transition-colors"
        >
          <ArrowRightOnRectangleIcon
            className="mr-3 flex-shrink-0 h-5 w-5 text-gray-400 group-hover:text-gray-500"
            aria-hidden="true"
          />
          Sign Out
        </button>
      </div>
    </div>
  )
}
'use client'

import { useEffect, useState } from 'react'
import { apiClient } from '@/lib/api'
import { LoadingSpinner } from '@/components/ui/LoadingSpinner'
import { 
  UsersIcon, 
  DocumentTextIcon, 
  ChartBarIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon
} from '@heroicons/react/24/outline'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts'

interface UserStats {
  total_users: number
  active_users: number
  patient_users: number
  admin_users: number
  reports_processed: number
  cartoons_generated: number
  solutions_provided: number
  last_updated: string
}

interface SystemHealth {
  status: string
  services: Record<string, string>
  database_status: string
  rag_status: string
  audit_status: string
  last_check: string
}

interface SystemMetrics {
  cpu_usage: number
  memory_usage: number
  disk_usage: number
  active_connections: number
  request_rate: number
  error_rate: number
  uptime_seconds: number
  last_updated: string
}

export function DashboardOverview() {
  const [userStats, setUserStats] = useState<UserStats | null>(null)
  const [systemHealth, setSystemHealth] = useState<SystemHealth | null>(null)
  const [systemMetrics, setSystemMetrics] = useState<SystemMetrics | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    loadDashboardData()
  }, [])

  const loadDashboardData = async () => {
    try {
      setIsLoading(true)
      setError('')

      console.log('Loading dashboard data...')
      console.log('API Base URL:', apiClient.defaults.baseURL)

      const [statsResponse, healthResponse, metricsResponse] = await Promise.all([
        apiClient.get('/api/v1/stats/users'),
        apiClient.get('/health'),
        apiClient.get('/api/v1/system/metrics')
      ])

      console.log('Dashboard data loaded successfully:', {
        stats: statsResponse.data,
        health: healthResponse.data,
        metrics: metricsResponse.data
      })

      setUserStats(statsResponse.data)
      setSystemHealth(healthResponse.data)
      setSystemMetrics(metricsResponse.data)
    } catch (err: any) {
      console.error('Error loading dashboard data:', err)
      console.error('Error details:', {
        message: err.message,
        response: err.response?.data,
        status: err.response?.status,
        config: err.config
      })
      setError('Failed to load dashboard data')
    } finally {
      setIsLoading(false)
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="large" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-md p-4">
        <div className="flex">
          <ExclamationTriangleIcon className="h-5 w-5 text-red-400" />
          <div className="ml-3">
            <h3 className="text-sm font-medium text-red-800">Error</h3>
            <p className="mt-1 text-sm text-red-700">{error}</p>
            <button
              onClick={loadDashboardData}
              className="mt-2 text-sm text-red-600 hover:text-red-500 underline"
            >
              Try again
            </button>
          </div>
        </div>
      </div>
    )
  }

  // Mock chart data for demonstration
  const activityData = [
    { name: 'Mon', uploads: 24, analyses: 18, cartoons: 15 },
    { name: 'Tue', uploads: 32, analyses: 28, cartoons: 22 },
    { name: 'Wed', uploads: 28, analyses: 25, cartoons: 20 },
    { name: 'Thu', uploads: 35, analyses: 30, cartoons: 25 },
    { name: 'Fri', uploads: 42, analyses: 38, cartoons: 32 },
    { name: 'Sat', uploads: 18, analyses: 15, cartoons: 12 },
    { name: 'Sun', uploads: 15, analyses: 12, cartoons: 10 },
  ]

  const systemUsageData = [
    { name: 'CPU', usage: systemMetrics?.cpu_usage || 0 },
    { name: 'Memory', usage: systemMetrics?.memory_usage || 0 },
    { name: 'Disk', usage: systemMetrics?.disk_usage || 0 },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard Overview</h1>
        <p className="mt-1 text-sm text-gray-500">
          Monitor system performance and user activity
        </p>
      </div>

      {/* System Health Status */}
      <div className="bg-white overflow-hidden shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <div className="flex items-center">
            {systemHealth?.status === 'healthy' ? (
              <CheckCircleIcon className="h-8 w-8 text-green-500" />
            ) : (
              <ExclamationTriangleIcon className="h-8 w-8 text-yellow-500" />
            )}
            <div className="ml-3">
              <h3 className="text-lg font-medium text-gray-900">
                System Status: {systemHealth?.status || 'Unknown'}
              </h3>
              <p className="text-sm text-gray-500">
                Last checked: {systemHealth?.last_check ? new Date(systemHealth.last_check).toLocaleString() : 'Unknown'}
              </p>
            </div>
          </div>
          <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
            {systemHealth?.services && Object.entries(systemHealth.services).map(([service, status]) => (
              <div key={service} className="flex items-center">
                <div className={`h-2 w-2 rounded-full mr-2 ${status === 'healthy' ? 'bg-green-400' : 'bg-red-400'}`} />
                <span className="text-sm text-gray-600 capitalize">{service.replace('_', ' ')}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <div className="stat-card">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <UsersIcon className="h-8 w-8 text-primary-600" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="stat-card-title">Total Users</dt>
                <dd className="stat-card-value">{userStats?.total_users || 0}</dd>
              </dl>
            </div>
          </div>
          <div className="mt-3 text-sm text-gray-500">
            {userStats?.active_users || 0} active users
          </div>
        </div>

        <div className="stat-card">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <DocumentTextIcon className="h-8 w-8 text-green-600" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="stat-card-title">Reports Processed</dt>
                <dd className="stat-card-value">{userStats?.reports_processed || 0}</dd>
              </dl>
            </div>
          </div>
          <div className="mt-3 text-sm text-gray-500">
            {userStats?.cartoons_generated || 0} cartoons generated
          </div>
        </div>

        <div className="stat-card">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <ChartBarIcon className="h-8 w-8 text-blue-600" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="stat-card-title">Solutions Provided</dt>
                <dd className="stat-card-value">{userStats?.solutions_provided || 0}</dd>
              </dl>
            </div>
          </div>
          <div className="mt-3 text-sm text-gray-500">
            Personalized recommendations
          </div>
        </div>

        <div className="stat-card">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <div className="h-8 w-8 bg-purple-100 rounded-full flex items-center justify-center">
                <span className="text-purple-600 font-semibold">%</span>
              </div>
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="stat-card-title">Error Rate</dt>
                <dd className="stat-card-value">{((systemMetrics?.error_rate || 0) * 100).toFixed(1)}%</dd>
              </dl>
            </div>
          </div>
          <div className="mt-3 text-sm text-gray-500">
            {systemMetrics?.request_rate || 0} req/sec
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Activity Chart */}
        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Weekly Activity</h3>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={activityData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="uploads" stroke="#3b82f6" strokeWidth={2} />
                <Line type="monotone" dataKey="analyses" stroke="#10b981" strokeWidth={2} />
                <Line type="monotone" dataKey="cartoons" stroke="#f59e0b" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* System Usage Chart */}
        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">System Usage</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={systemUsageData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis domain={[0, 100]} />
                <Tooltip formatter={(value) => [`${value}%`, 'Usage']} />
                <Bar dataKey="usage" fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="bg-white overflow-hidden shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">System Information</h3>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div>
              <dt className="text-sm font-medium text-gray-500">Uptime</dt>
              <dd className="mt-1 text-sm text-gray-900">
                {systemMetrics ? Math.floor(systemMetrics.uptime_seconds / 3600) : 0} hours
              </dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-gray-500">Active Connections</dt>
              <dd className="mt-1 text-sm text-gray-900">{systemMetrics?.active_connections || 0}</dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-gray-500">Last Updated</dt>
              <dd className="mt-1 text-sm text-gray-900">
                {userStats?.last_updated ? new Date(userStats.last_updated).toLocaleString() : 'Unknown'}
              </dd>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
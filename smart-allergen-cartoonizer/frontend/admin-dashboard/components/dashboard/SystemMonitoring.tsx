'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import { LoadingSpinner } from '@/components/ui/LoadingSpinner'
import { 
  CpuChipIcon,
  CircleStackIcon,
  ServerIcon,
  WrenchScrewdriverIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  ArrowPathIcon
} from '@heroicons/react/24/outline'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area } from 'recharts'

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

interface SystemHealth {
  status: string
  services: Record<string, string>
  database_status: string
  rag_status: string
  audit_status: string
  last_check: string
}

export function SystemMonitoring() {
  const [metrics, setMetrics] = useState<SystemMetrics | null>(null)
  const [health, setHealth] = useState<SystemHealth | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')
  const [isPerformingMaintenance, setIsPerformingMaintenance] = useState(false)
  const [maintenanceSuccess, setMaintenanceSuccess] = useState('')

  // Mock historical data for charts
  const [cpuHistory] = useState([
    { time: '00:00', cpu: 25, memory: 68, disk: 45 },
    { time: '04:00', cpu: 30, memory: 72, disk: 45 },
    { time: '08:00', cpu: 45, memory: 78, disk: 46 },
    { time: '12:00', cpu: 55, memory: 82, disk: 47 },
    { time: '16:00', cpu: 40, memory: 75, disk: 47 },
    { time: '20:00', cpu: 35, memory: 70, disk: 48 },
  ])

  const [requestHistory] = useState([
    { time: '00:00', requests: 12, errors: 0.5 },
    { time: '04:00', requests: 8, errors: 0.2 },
    { time: '08:00', requests: 25, errors: 1.2 },
    { time: '12:00', requests: 45, errors: 2.1 },
    { time: '16:00', requests: 38, errors: 1.8 },
    { time: '20:00', requests: 28, errors: 1.0 },
  ])

  useEffect(() => {
    loadSystemData()
    
    // Set up auto-refresh every 30 seconds
    const interval = setInterval(loadSystemData, 30000)
    return () => clearInterval(interval)
  }, [])

  const loadSystemData = async () => {
    try {
      setIsLoading(true)
      setError('')

      const [metricsResponse, healthResponse] = await Promise.all([
        api.getSystemMetrics(),
        api.getSystemHealth()
      ])

      setMetrics(metricsResponse.data)
      setHealth(healthResponse.data)
    } catch (err: any) {
      console.error('Error loading system data:', err)
      setError('Failed to load system data')
    } finally {
      setIsLoading(false)
    }
  }

  const performMaintenance = async (action: string) => {
    try {
      setIsPerformingMaintenance(true)
      setError('')

      await api.performMaintenance(action)
      
      setMaintenanceSuccess(`${action.replace('_', ' ')} completed successfully!`)
      
      // Reload system data
      loadSystemData()
      
      // Clear success message after 3 seconds
      setTimeout(() => setMaintenanceSuccess(''), 3000)
    } catch (err: any) {
      console.error('Error performing maintenance:', err)
      setError('Failed to perform maintenance operation')
    } finally {
      setIsPerformingMaintenance(false)
    }
  }

  const formatUptime = (seconds: number) => {
    const days = Math.floor(seconds / 86400)
    const hours = Math.floor((seconds % 86400) / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    
    if (days > 0) {
      return `${days}d ${hours}h ${minutes}m`
    } else if (hours > 0) {
      return `${hours}h ${minutes}m`
    } else {
      return `${minutes}m`
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'healthy':
        return 'text-green-600 bg-green-100'
      case 'degraded':
        return 'text-yellow-600 bg-yellow-100'
      case 'unhealthy':
        return 'text-red-600 bg-red-100'
      default:
        return 'text-gray-600 bg-gray-100'
    }
  }

  const getUsageColor = (usage: number) => {
    if (usage >= 90) return 'bg-red-500'
    if (usage >= 75) return 'bg-yellow-500'
    return 'bg-green-500'
  }

  if (isLoading && !metrics) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="large" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">System Monitoring</h1>
          <p className="mt-1 text-sm text-gray-500">
            Monitor system performance and health metrics
          </p>
        </div>
        <button
          onClick={loadSystemData}
          disabled={isLoading}
          className="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <ArrowPathIcon className={`h-4 w-4 mr-2 ${isLoading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      {/* Success Message */}
      {maintenanceSuccess && (
        <div className="bg-green-50 border border-green-200 rounded-md p-4">
          <div className="flex">
            <CheckCircleIcon className="h-5 w-5 text-green-400" />
            <div className="ml-3">
              <p className="text-sm text-green-700">{maintenanceSuccess}</p>
            </div>
          </div>
        </div>
      )}

      {/* Error Message */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-md p-4">
          <div className="flex">
            <ExclamationTriangleIcon className="h-5 w-5 text-red-400" />
            <div className="ml-3">
              <h3 className="text-sm font-medium text-red-800">Error</h3>
              <p className="mt-1 text-sm text-red-700">{error}</p>
            </div>
          </div>
        </div>
      )}

      {/* System Status */}
      <div className="bg-white overflow-hidden shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-gray-900">System Status</h3>
            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(health?.status || 'unknown')}`}>
              {health?.status || 'Unknown'}
            </span>
          </div>
          
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {health?.services && Object.entries(health.services).map(([service, status]) => (
              <div key={service} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center">
                  <div className={`h-3 w-3 rounded-full mr-3 ${status === 'healthy' ? 'bg-green-400' : 'bg-red-400'}`} />
                  <span className="text-sm font-medium text-gray-900 capitalize">
                    {service.replace('_', ' ')}
                  </span>
                </div>
                <span className={`text-xs font-medium ${status === 'healthy' ? 'text-green-600' : 'text-red-600'}`}>
                  {status}
                </span>
              </div>
            ))}
          </div>
          
          <div className="mt-4 text-sm text-gray-500">
            Last checked: {health?.last_check ? new Date(health.last_check).toLocaleString() : 'Unknown'}
          </div>
        </div>
      </div>

      {/* Resource Usage */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <CpuChipIcon className="h-6 w-6 text-gray-400" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">CPU Usage</dt>
                  <dd className="text-lg font-medium text-gray-900">{metrics?.cpu_usage.toFixed(1)}%</dd>
                </dl>
              </div>
            </div>
            <div className="mt-3">
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className={`h-2 rounded-full ${getUsageColor(metrics?.cpu_usage || 0)}`}
                  style={{ width: `${metrics?.cpu_usage || 0}%` }}
                />
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <CircleStackIcon className="h-6 w-6 text-gray-400" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">Memory Usage</dt>
                  <dd className="text-lg font-medium text-gray-900">{metrics?.memory_usage.toFixed(1)}%</dd>
                </dl>
              </div>
            </div>
            <div className="mt-3">
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className={`h-2 rounded-full ${getUsageColor(metrics?.memory_usage || 0)}`}
                  style={{ width: `${metrics?.memory_usage || 0}%` }}
                />
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <ServerIcon className="h-6 w-6 text-gray-400" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">Disk Usage</dt>
                  <dd className="text-lg font-medium text-gray-900">{metrics?.disk_usage.toFixed(1)}%</dd>
                </dl>
              </div>
            </div>
            <div className="mt-3">
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className={`h-2 rounded-full ${getUsageColor(metrics?.disk_usage || 0)}`}
                  style={{ width: `${metrics?.disk_usage || 0}%` }}
                />
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="h-6 w-6 bg-blue-100 rounded-full flex items-center justify-center">
                  <span className="text-blue-600 font-semibold text-xs">UP</span>
                </div>
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">Uptime</dt>
                  <dd className="text-lg font-medium text-gray-900">
                    {formatUptime(metrics?.uptime_seconds || 0)}
                  </dd>
                </dl>
              </div>
            </div>
            <div className="mt-3 text-sm text-gray-500">
              {metrics?.active_connections || 0} active connections
            </div>
          </div>
        </div>
      </div>

      {/* Performance Charts */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Resource Usage Chart */}
        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Resource Usage (24h)</h3>
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={cpuHistory}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="time" />
                <YAxis domain={[0, 100]} />
                <Tooltip formatter={(value) => [`${value}%`, '']} />
                <Area type="monotone" dataKey="cpu" stackId="1" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.6} />
                <Area type="monotone" dataKey="memory" stackId="2" stroke="#10b981" fill="#10b981" fillOpacity={0.6} />
                <Area type="monotone" dataKey="disk" stackId="3" stroke="#f59e0b" fill="#f59e0b" fillOpacity={0.6} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Request Rate Chart */}
        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Request Rate & Errors (24h)</h3>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={requestHistory}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="time" />
                <YAxis yAxisId="left" />
                <YAxis yAxisId="right" orientation="right" />
                <Tooltip />
                <Line yAxisId="left" type="monotone" dataKey="requests" stroke="#3b82f6" strokeWidth={2} />
                <Line yAxisId="right" type="monotone" dataKey="errors" stroke="#ef4444" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* System Information */}
      <div className="bg-white overflow-hidden shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">System Information</h3>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div>
              <dt className="text-sm font-medium text-gray-500">Request Rate</dt>
              <dd className="mt-1 text-sm text-gray-900">{metrics?.request_rate.toFixed(1)} req/sec</dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-gray-500">Error Rate</dt>
              <dd className="mt-1 text-sm text-gray-900">{((metrics?.error_rate || 0) * 100).toFixed(2)}%</dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-gray-500">Active Connections</dt>
              <dd className="mt-1 text-sm text-gray-900">{metrics?.active_connections || 0}</dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-gray-500">Last Updated</dt>
              <dd className="mt-1 text-sm text-gray-900">
                {metrics?.last_updated ? new Date(metrics.last_updated).toLocaleString() : 'Unknown'}
              </dd>
            </div>
          </div>
        </div>
      </div>

      {/* Maintenance Actions */}
      <div className="bg-white overflow-hidden shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">System Maintenance</h3>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <button
              onClick={() => performMaintenance('cleanup_logs')}
              disabled={isPerformingMaintenance}
              className="flex items-center justify-center px-4 py-2 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <WrenchScrewdriverIcon className="h-4 w-4 mr-2" />
              Cleanup Logs
            </button>
            <button
              onClick={() => performMaintenance('refresh_cache')}
              disabled={isPerformingMaintenance}
              className="flex items-center justify-center px-4 py-2 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <ArrowPathIcon className="h-4 w-4 mr-2" />
              Refresh Cache
            </button>
            <button
              onClick={() => performMaintenance('update_embeddings')}
              disabled={isPerformingMaintenance}
              className="flex items-center justify-center px-4 py-2 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <CircleStackIcon className="h-4 w-4 mr-2" />
              Update Embeddings
            </button>
          </div>
          <p className="mt-2 text-sm text-gray-500">
            Perform routine maintenance operations to keep the system running smoothly.
          </p>
        </div>
      </div>
    </div>
  )
}
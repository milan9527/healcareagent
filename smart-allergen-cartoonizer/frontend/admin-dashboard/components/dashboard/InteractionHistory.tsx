'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import { LoadingSpinner } from '@/components/ui/LoadingSpinner'
import { 
  ChatBubbleLeftRightIcon,
  FunnelIcon,
  EyeIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  XCircleIcon,
  ClockIcon
} from '@heroicons/react/24/outline'

interface Interaction {
  interaction_id: string
  user_id: string
  session_id: string
  interaction_type: string
  timestamp: string
  duration_seconds: number
  outcome: string
  request_data?: Record<string, any>
  response_data?: Record<string, any>
  error_details?: string
  user_agent: string
  ip_address: string
}

interface InteractionResponse {
  interactions: Interaction[]
  total: number
  page: number
  page_size: number
}

export function InteractionHistory() {
  const [interactions, setInteractions] = useState<Interaction[]>([])
  const [totalInteractions, setTotalInteractions] = useState(0)
  const [currentPage, setCurrentPage] = useState(1)
  const [pageSize] = useState(20)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')
  const [userIdFilter, setUserIdFilter] = useState('')
  const [interactionTypeFilter, setInteractionTypeFilter] = useState('')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [selectedInteraction, setSelectedInteraction] = useState<Interaction | null>(null)
  const [showInteractionDetails, setShowInteractionDetails] = useState(false)

  const interactionTypes = [
    'file_upload',
    'analysis_request',
    'solution_view',
    'cartoon_generation'
  ]

  useEffect(() => {
    loadInteractions()
  }, [currentPage, userIdFilter, interactionTypeFilter, startDate, endDate])

  const loadInteractions = async () => {
    try {
      setIsLoading(true)
      setError('')

      const params: any = {
        page: currentPage,
        page_size: pageSize,
      }

      if (userIdFilter) {
        params.user_id = userIdFilter
      }

      if (interactionTypeFilter) {
        params.interaction_type = interactionTypeFilter
      }

      if (startDate) {
        params.start_date = startDate
      }

      if (endDate) {
        params.end_date = endDate
      }

      const response = await api.getInteractions(params)
      const data: InteractionResponse = response.data

      setInteractions(data.interactions)
      setTotalInteractions(data.total)
    } catch (err: any) {
      console.error('Error loading interactions:', err)
      setError('Failed to load interaction history')
    } finally {
      setIsLoading(false)
    }
  }

  const viewInteractionDetails = (interaction: Interaction) => {
    setSelectedInteraction(interaction)
    setShowInteractionDetails(true)
  }

  const getOutcomeIcon = (outcome: string) => {
    switch (outcome) {
      case 'success':
        return <CheckCircleIcon className="h-5 w-5 text-green-500" />
      case 'error':
        return <XCircleIcon className="h-5 w-5 text-red-500" />
      default:
        return <ClockIcon className="h-5 w-5 text-yellow-500" />
    }
  }

  const getOutcomeColor = (outcome: string) => {
    switch (outcome) {
      case 'success':
        return 'bg-green-100 text-green-800'
      case 'error':
        return 'bg-red-100 text-red-800'
      default:
        return 'bg-yellow-100 text-yellow-800'
    }
  }

  const getInteractionTypeColor = (type: string) => {
    switch (type) {
      case 'file_upload':
        return 'bg-blue-100 text-blue-800'
      case 'analysis_request':
        return 'bg-purple-100 text-purple-800'
      case 'solution_view':
        return 'bg-green-100 text-green-800'
      case 'cartoon_generation':
        return 'bg-orange-100 text-orange-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const formatDuration = (seconds: number) => {
    if (seconds < 60) {
      return `${seconds}s`
    } else if (seconds < 3600) {
      return `${Math.floor(seconds / 60)}m ${seconds % 60}s`
    } else {
      return `${Math.floor(seconds / 3600)}h ${Math.floor((seconds % 3600) / 60)}m`
    }
  }

  const totalPages = Math.ceil(totalInteractions / pageSize)

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Interaction History</h1>
        <p className="mt-1 text-sm text-gray-500">
          Monitor user interactions and system usage patterns
        </p>
      </div>

      {/* Filters */}
      <div className="bg-white shadow rounded-lg p-6">
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
          <div>
            <label className="block text-sm font-medium text-gray-700">User ID</label>
            <input
              type="text"
              placeholder="Enter user ID..."
              value={userIdFilter}
              onChange={(e) => setUserIdFilter(e.target.value)}
              className="mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Interaction Type</label>
            <select
              value={interactionTypeFilter}
              onChange={(e) => setInteractionTypeFilter(e.target.value)}
              className="mt-1 block w-full pl-3 pr-10 py-2 text-base border-gray-300 focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm rounded-md"
            >
              <option value="">All Types</option>
              {interactionTypes.map((type) => (
                <option key={type} value={type}>
                  {type.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Start Date</label>
            <input
              type="datetime-local"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">End Date</label>
            <input
              type="datetime-local"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              className="mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
            />
          </div>

          <div className="flex items-end">
            <button
              onClick={() => {
                setUserIdFilter('')
                setInteractionTypeFilter('')
                setStartDate('')
                setEndDate('')
                setCurrentPage(1)
              }}
              className="w-full btn-secondary"
            >
              Clear Filters
            </button>
          </div>
        </div>

        {/* Stats */}
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-4">
          <div className="bg-gray-50 rounded-lg p-4">
            <div className="text-sm font-medium text-gray-500">Total Interactions</div>
            <div className="text-2xl font-bold text-gray-900">{totalInteractions}</div>
          </div>
          <div className="bg-gray-50 rounded-lg p-4">
            <div className="text-sm font-medium text-gray-500">Successful</div>
            <div className="text-2xl font-bold text-green-600">
              {interactions.filter(i => i.outcome === 'success').length}
            </div>
          </div>
          <div className="bg-gray-50 rounded-lg p-4">
            <div className="text-sm font-medium text-gray-500">Errors</div>
            <div className="text-2xl font-bold text-red-600">
              {interactions.filter(i => i.outcome === 'error').length}
            </div>
          </div>
          <div className="bg-gray-50 rounded-lg p-4">
            <div className="text-sm font-medium text-gray-500">Avg Duration</div>
            <div className="text-2xl font-bold text-blue-600">
              {interactions.length > 0 
                ? formatDuration(Math.round(interactions.reduce((sum, i) => sum + i.duration_seconds, 0) / interactions.length))
                : '0s'
              }
            </div>
          </div>
        </div>
      </div>

      {/* Interactions Table */}
      <div className="bg-white shadow overflow-hidden sm:rounded-md">
        {isLoading ? (
          <div className="flex items-center justify-center h-64">
            <LoadingSpinner size="large" />
          </div>
        ) : error ? (
          <div className="p-6">
            <div className="bg-red-50 border border-red-200 rounded-md p-4">
              <div className="flex">
                <ExclamationTriangleIcon className="h-5 w-5 text-red-400" />
                <div className="ml-3">
                  <h3 className="text-sm font-medium text-red-800">Error</h3>
                  <p className="mt-1 text-sm text-red-700">{error}</p>
                  <button
                    onClick={loadInteractions}
                    className="mt-2 text-sm text-red-600 hover:text-red-500 underline"
                  >
                    Try again
                  </button>
                </div>
              </div>
            </div>
          </div>
        ) : (
          <>
            <ul className="divide-y divide-gray-200">
              {interactions.map((interaction) => (
                <li key={interaction.interaction_id}>
                  <div className="px-4 py-4 hover:bg-gray-50">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center">
                        <div className="flex-shrink-0">
                          <ChatBubbleLeftRightIcon className="h-10 w-10 text-gray-400" />
                        </div>
                        <div className="ml-4">
                          <div className="flex items-center space-x-2">
                            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getInteractionTypeColor(interaction.interaction_type)}`}>
                              {interaction.interaction_type.replace('_', ' ')}
                            </span>
                            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getOutcomeColor(interaction.outcome)}`}>
                              {interaction.outcome}
                            </span>
                            {getOutcomeIcon(interaction.outcome)}
                          </div>
                          <div className="mt-1">
                            <p className="text-sm font-medium text-gray-900">
                              Session: {interaction.session_id}
                            </p>
                            <p className="text-sm text-gray-500">
                              User: {interaction.user_id} • 
                              Duration: {formatDuration(interaction.duration_seconds)} • 
                              {new Date(interaction.timestamp).toLocaleString()}
                            </p>
                            <p className="text-sm text-gray-500">
                              IP: {interaction.ip_address}
                            </p>
                          </div>
                          
                          {/* Request/Response Summary */}
                          <div className="mt-2 text-sm text-gray-600">
                            {interaction.request_data && (
                              <div>
                                <span className="font-medium">Request: </span>
                                {interaction.request_data.file_type && (
                                  <span>File: {interaction.request_data.file_type}</span>
                                )}
                                {interaction.request_data.file_size && (
                                  <span> ({Math.round(interaction.request_data.file_size / 1024)} KB)</span>
                                )}
                                {interaction.request_data.analysis_type && (
                                  <span>Analysis: {interaction.request_data.analysis_type}</span>
                                )}
                              </div>
                            )}
                            {interaction.response_data && (
                              <div>
                                <span className="font-medium">Response: </span>
                                {interaction.response_data.severity_level && (
                                  <span>Severity: {interaction.response_data.severity_level}</span>
                                )}
                                {interaction.response_data.cartoon_generated && (
                                  <span> • Cartoon generated</span>
                                )}
                                {interaction.response_data.solutions_count && (
                                  <span> • {interaction.response_data.solutions_count} solutions</span>
                                )}
                              </div>
                            )}
                            {interaction.error_details && (
                              <div className="text-red-600">
                                <span className="font-medium">Error: </span>
                                {interaction.error_details}
                              </div>
                            )}
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <button
                          onClick={() => viewInteractionDetails(interaction)}
                          className="inline-flex items-center px-3 py-1 border border-gray-300 shadow-sm text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                        >
                          <EyeIcon className="h-4 w-4 mr-1" />
                          View Details
                        </button>
                      </div>
                    </div>
                  </div>
                </li>
              ))}
            </ul>

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="bg-white px-4 py-3 flex items-center justify-between border-t border-gray-200 sm:px-6">
                <div className="flex-1 flex justify-between sm:hidden">
                  <button
                    onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
                    disabled={currentPage === 1}
                    className="relative inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    Previous
                  </button>
                  <button
                    onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))}
                    disabled={currentPage === totalPages}
                    className="ml-3 relative inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    Next
                  </button>
                </div>
                <div className="hidden sm:flex-1 sm:flex sm:items-center sm:justify-between">
                  <div>
                    <p className="text-sm text-gray-700">
                      Showing{' '}
                      <span className="font-medium">{(currentPage - 1) * pageSize + 1}</span>
                      {' '}to{' '}
                      <span className="font-medium">
                        {Math.min(currentPage * pageSize, totalInteractions)}
                      </span>
                      {' '}of{' '}
                      <span className="font-medium">{totalInteractions}</span>
                      {' '}results
                    </p>
                  </div>
                  <div>
                    <nav className="relative z-0 inline-flex rounded-md shadow-sm -space-x-px">
                      <button
                        onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
                        disabled={currentPage === 1}
                        className="relative inline-flex items-center px-2 py-2 rounded-l-md border border-gray-300 bg-white text-sm font-medium text-gray-500 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        Previous
                      </button>
                      {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                        const page = i + 1
                        return (
                          <button
                            key={page}
                            onClick={() => setCurrentPage(page)}
                            className={`relative inline-flex items-center px-4 py-2 border text-sm font-medium ${
                              currentPage === page
                                ? 'z-10 bg-primary-50 border-primary-500 text-primary-600'
                                : 'bg-white border-gray-300 text-gray-500 hover:bg-gray-50'
                            }`}
                          >
                            {page}
                          </button>
                        )
                      })}
                      <button
                        onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))}
                        disabled={currentPage === totalPages}
                        className="relative inline-flex items-center px-2 py-2 rounded-r-md border border-gray-300 bg-white text-sm font-medium text-gray-500 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        Next
                      </button>
                    </nav>
                  </div>
                </div>
              </div>
            )}
          </>
        )}
      </div>

      {/* Interaction Details Modal */}
      {showInteractionDetails && selectedInteraction && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-3/4 max-w-4xl shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-medium text-gray-900">Interaction Details</h3>
                <button
                  onClick={() => setShowInteractionDetails(false)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <span className="sr-only">Close</span>
                  <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
              
              <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
                <div className="space-y-4">
                  <div>
                    <h4 className="text-sm font-medium text-gray-900">Basic Information</h4>
                    <dl className="mt-2 space-y-2">
                      <div>
                        <dt className="text-sm font-medium text-gray-500">Interaction ID</dt>
                        <dd className="text-sm text-gray-900">{selectedInteraction.interaction_id}</dd>
                      </div>
                      <div>
                        <dt className="text-sm font-medium text-gray-500">User ID</dt>
                        <dd className="text-sm text-gray-900">{selectedInteraction.user_id}</dd>
                      </div>
                      <div>
                        <dt className="text-sm font-medium text-gray-500">Session ID</dt>
                        <dd className="text-sm text-gray-900">{selectedInteraction.session_id}</dd>
                      </div>
                      <div>
                        <dt className="text-sm font-medium text-gray-500">Type</dt>
                        <dd className="text-sm text-gray-900">{selectedInteraction.interaction_type}</dd>
                      </div>
                      <div>
                        <dt className="text-sm font-medium text-gray-500">Outcome</dt>
                        <dd className="text-sm text-gray-900">{selectedInteraction.outcome}</dd>
                      </div>
                      <div>
                        <dt className="text-sm font-medium text-gray-500">Duration</dt>
                        <dd className="text-sm text-gray-900">{formatDuration(selectedInteraction.duration_seconds)}</dd>
                      </div>
                      <div>
                        <dt className="text-sm font-medium text-gray-500">Timestamp</dt>
                        <dd className="text-sm text-gray-900">{new Date(selectedInteraction.timestamp).toLocaleString()}</dd>
                      </div>
                      <div>
                        <dt className="text-sm font-medium text-gray-500">IP Address</dt>
                        <dd className="text-sm text-gray-900">{selectedInteraction.ip_address}</dd>
                      </div>
                    </dl>
                  </div>
                </div>

                <div className="space-y-4">
                  {selectedInteraction.request_data && (
                    <div>
                      <h4 className="text-sm font-medium text-gray-900">Request Data</h4>
                      <pre className="mt-2 p-3 bg-gray-50 rounded text-xs overflow-x-auto">
                        {JSON.stringify(selectedInteraction.request_data, null, 2)}
                      </pre>
                    </div>
                  )}

                  {selectedInteraction.response_data && (
                    <div>
                      <h4 className="text-sm font-medium text-gray-900">Response Data</h4>
                      <pre className="mt-2 p-3 bg-gray-50 rounded text-xs overflow-x-auto">
                        {JSON.stringify(selectedInteraction.response_data, null, 2)}
                      </pre>
                    </div>
                  )}

                  {selectedInteraction.error_details && (
                    <div>
                      <h4 className="text-sm font-medium text-gray-900">Error Details</h4>
                      <div className="mt-2 p-3 bg-red-50 rounded text-sm text-red-700">
                        {selectedInteraction.error_details}
                      </div>
                    </div>
                  )}

                  <div>
                    <h4 className="text-sm font-medium text-gray-900">User Agent</h4>
                    <div className="mt-2 p-3 bg-gray-50 rounded text-xs">
                      {selectedInteraction.user_agent}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
'use client'

import { useState } from 'react'
import Image from 'next/image'
import { ArrowDownTrayIcon, ShareIcon, PrinterIcon } from '@heroicons/react/24/outline'

interface Cartoon {
  imageUrl: string
  description: string
  severity?: 'low' | 'moderate' | 'high' | 'severe'
}

interface CartoonDisplayProps {
  cartoon: Cartoon
}

// Helper functions for severity-specific display
const getSeverityBackground = (severity?: string) => {
  switch (severity?.toLowerCase()) {
    case 'low':
      return 'bg-gradient-to-br from-green-100 to-emerald-100'
    case 'moderate':
      return 'bg-gradient-to-br from-yellow-100 to-amber-100'
    case 'high':
      return 'bg-gradient-to-br from-orange-100 to-red-100'
    case 'severe':
      return 'bg-gradient-to-br from-red-100 to-pink-100'
    default:
      return 'bg-gradient-to-br from-blue-100 to-purple-100'
  }
}

const getSeverityIcon = (severity?: string) => {
  switch (severity?.toLowerCase()) {
    case 'low':
      return (
        <div className="mb-4">
          <div className="text-6xl mb-2">🏠</div>
          <div className="text-3xl">😊🦠💨</div>
        </div>
      )
    case 'moderate':
      return (
        <div className="mb-4">
          <div className="text-6xl mb-2">🏠</div>
          <div className="text-3xl">😐🦠⚠️</div>
        </div>
      )
    case 'high':
      return (
        <div className="mb-4">
          <div className="text-6xl mb-2">🏠</div>
          <div className="text-3xl">😟🦠🚨</div>
        </div>
      )
    case 'severe':
      return (
        <div className="mb-4">
          <div className="text-6xl mb-2">🏠</div>
          <div className="text-3xl">😰🦠🆘</div>
        </div>
      )
    default:
      return (
        <div className="mb-4">
          <div className="text-6xl mb-2">🏠</div>
          <div className="text-3xl">🦠➡️🚫</div>
        </div>
      )
  }
}

const getSeverityTitle = (severity?: string) => {
  switch (severity?.toLowerCase()) {
    case 'low':
      return 'Low Dust Mite Sensitivity'
    case 'moderate':
      return 'Moderate Dust Mite Sensitivity'
    case 'high':
      return 'High Dust Mite Sensitivity'
    case 'severe':
      return 'Severe Dust Mite Sensitivity'
    default:
      return 'Dust Mite Prevention'
  }
}

const getSeverityMessage = (severity?: string) => {
  switch (severity?.toLowerCase()) {
    case 'low':
      return 'Basic prevention measures should be sufficient!'
    case 'moderate':
      return 'Regular cleaning and allergen control recommended.'
    case 'high':
      return 'Comprehensive allergen management needed.'
    case 'severe':
      return 'Urgent allergen avoidance and medical care required.'
    default:
      return 'Keep your home clean and allergen-free!'
  }
}

export function CartoonDisplay({ cartoon }: CartoonDisplayProps) {
  const [imageLoaded, setImageLoaded] = useState(false)
  const [imageError, setImageError] = useState(false)

  const handleDownload = () => {
    // In a real implementation, this would download the actual cartoon image
    const link = document.createElement('a')
    link.href = cartoon.imageUrl
    link.download = 'allergen-cartoon.png'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  const handleShare = async () => {
    if (navigator.share) {
      try {
        await navigator.share({
          title: 'My Allergen Cartoon',
          text: cartoon.description,
          url: window.location.href,
        })
      } catch (err) {
        console.log('Error sharing:', err)
      }
    } else {
      // Fallback: copy to clipboard
      navigator.clipboard.writeText(window.location.href)
      alert('Link copied to clipboard!')
    }
  }

  const handlePrint = () => {
    window.print()
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-semibold">Your Personalized Cartoon</h2>
        <div className="flex space-x-2">
          <button
            onClick={handleDownload}
            className="p-2 text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-lg transition-colors"
            title="Download"
          >
            <ArrowDownTrayIcon className="h-5 w-5" />
          </button>
          <button
            onClick={handleShare}
            className="p-2 text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-lg transition-colors"
            title="Share"
          >
            <ShareIcon className="h-5 w-5" />
          </button>
          <button
            onClick={handlePrint}
            className="p-2 text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-lg transition-colors"
            title="Print"
          >
            <PrinterIcon className="h-5 w-5" />
          </button>
        </div>
      </div>

      <div className="text-center">
        <div className="relative inline-block">
          {!imageError ? (
            <div className="relative">
              {/* Placeholder while loading */}
              {!imageLoaded && (
                <div className="w-96 h-96 bg-gray-200 rounded-lg flex items-center justify-center">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
                </div>
              )}
              
              {/* Severity-specific cartoon display */}
              <div
                className={`w-96 h-96 rounded-lg border-2 border-gray-200 flex items-center justify-center ${
                  imageLoaded ? 'block' : 'hidden'
                } ${getSeverityBackground(cartoon.severity)}`}
                onLoad={() => setImageLoaded(true)}
              >
                <div className="text-center p-8">
                  {getSeverityIcon(cartoon.severity)}
                  <div className="text-lg font-medium text-gray-700 mb-2">
                    {getSeverityTitle(cartoon.severity)}
                  </div>
                  <div className="text-sm text-gray-600">
                    {getSeverityMessage(cartoon.severity)}
                  </div>
                </div>
              </div>
              
              {/* Simulate image loading */}
              {!imageLoaded && (
                <div className="hidden">
                  <img
                    src="/api/placeholder/400/400"
                    alt="Loading"
                    onLoad={() => setImageLoaded(true)}
                    onError={() => setImageError(true)}
                  />
                </div>
              )}
            </div>
          ) : (
            <div className="w-96 h-96 bg-gray-100 rounded-lg flex items-center justify-center border-2 border-gray-200">
              <div className="text-center p-8">
                <div className="text-4xl mb-4">🎨</div>
                <p className="text-gray-600">
                  Cartoon generation in progress...
                  <br />
                  <span className="text-sm">This feature will be available soon!</span>
                </p>
              </div>
            </div>
          )}
        </div>

        <div className="mt-6 max-w-md mx-auto">
          <p className="text-gray-700 leading-relaxed">
            {cartoon.description}
          </p>
        </div>

        <div className="mt-6 bg-green-50 border border-green-200 rounded-lg p-4 max-w-md mx-auto">
          <h3 className="font-medium text-green-900 mb-2">About Your Cartoon</h3>
          <p className="text-sm text-green-800">
            This personalized cartoon is designed to help you understand and remember 
            key prevention strategies for managing your dust mite allergies. Share it 
            with family members to help them understand your condition better!
          </p>
        </div>
      </div>

      {/* Simulate loading completion */}
      {!imageLoaded && (
        <script
          dangerouslySetInnerHTML={{
            __html: `
              setTimeout(() => {
                const event = new Event('load');
                document.dispatchEvent(event);
              }, 2000);
            `
          }}
        />
      )}
    </div>
  )
}
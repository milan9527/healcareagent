'use client'

import { useState } from 'react'
import { ChevronDownIcon, ChevronUpIcon, CheckCircleIcon, InformationCircleIcon } from '@heroicons/react/24/outline'

interface Solution {
  title: string
  description: string
  recommendations: string[]
}

interface SolutionPresentationProps {
  solutions: Solution[]
}

export function SolutionPresentation({ solutions }: SolutionPresentationProps) {
  const [expandedSolutions, setExpandedSolutions] = useState<Set<number>>(new Set([0]))

  const toggleSolution = (index: number) => {
    const newExpanded = new Set(expandedSolutions)
    if (newExpanded.has(index)) {
      newExpanded.delete(index)
    } else {
      newExpanded.add(index)
    }
    setExpandedSolutions(newExpanded)
  }

  const getSolutionIcon = (title: string) => {
    if (title.toLowerCase().includes('environmental')) {
      return '🏠'
    } else if (title.toLowerCase().includes('medical')) {
      return '💊'
    } else if (title.toLowerCase().includes('lifestyle')) {
      return '🏃‍♂️'
    } else if (title.toLowerCase().includes('dietary')) {
      return '🥗'
    }
    return '💡'
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="mb-6">
        <h2 className="text-2xl font-semibold mb-2">Personalized Treatment Solutions</h2>
        <p className="text-gray-600">
          Based on your allergen analysis, here are tailored recommendations to help manage your condition.
        </p>
      </div>

      <div className="space-y-4">
        {solutions.map((solution, index) => (
          <div key={index} className="border border-gray-200 rounded-lg overflow-hidden">
            <button
              onClick={() => toggleSolution(index)}
              className="w-full px-6 py-4 text-left bg-gray-50 hover:bg-gray-100 transition-colors focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <span className="text-2xl">{getSolutionIcon(solution.title)}</span>
                  <div>
                    <h3 className="font-semibold text-gray-900">{solution.title}</h3>
                    <p className="text-sm text-gray-600">{solution.description}</p>
                  </div>
                </div>
                {expandedSolutions.has(index) ? (
                  <ChevronUpIcon className="h-5 w-5 text-gray-500" />
                ) : (
                  <ChevronDownIcon className="h-5 w-5 text-gray-500" />
                )}
              </div>
            </button>

            {expandedSolutions.has(index) && (
              <div className="px-6 py-4 bg-white border-t border-gray-200">
                <h4 className="font-medium text-gray-900 mb-3">Recommended Actions:</h4>
                <ul className="space-y-3">
                  {solution.recommendations.map((recommendation, recIndex) => (
                    <li key={recIndex} className="flex items-start space-x-3">
                      <CheckCircleIcon className="h-5 w-5 text-green-600 mt-0.5 flex-shrink-0" />
                      <span className="text-gray-700">{recommendation}</span>
                    </li>
                  ))}
                </ul>

                {/* Additional context based on solution type */}
                {solution.title.toLowerCase().includes('medical') && (
                  <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
                    <div className="flex items-start space-x-2">
                      <InformationCircleIcon className="h-5 w-5 text-blue-600 mt-0.5 flex-shrink-0" />
                      <p className="text-sm text-blue-800">
                        <strong>Important:</strong> Always consult with your healthcare provider before 
                        starting any new medications or treatments. They can provide personalized medical 
                        advice based on your complete health history.
                      </p>
                    </div>
                  </div>
                )}

                {solution.title.toLowerCase().includes('environmental') && (
                  <div className="mt-4 p-3 bg-green-50 border border-green-200 rounded-lg">
                    <div className="flex items-start space-x-2">
                      <InformationCircleIcon className="h-5 w-5 text-green-600 mt-0.5 flex-shrink-0" />
                      <p className="text-sm text-green-800">
                        <strong>Pro Tip:</strong> Environmental changes often provide the most 
                        long-term relief. Start with the easiest changes first and gradually 
                        implement more comprehensive solutions.
                      </p>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Action Buttons */}
      <div className="mt-6 flex flex-col sm:flex-row gap-3">
        <button className="flex-1 bg-primary-500 text-white py-3 px-4 rounded-lg hover:bg-primary-600 transition-colors font-medium">
          Save My Plan
        </button>
        <button className="flex-1 border border-gray-300 text-gray-700 py-3 px-4 rounded-lg hover:bg-gray-50 transition-colors font-medium">
          Share with Doctor
        </button>
        <button className="flex-1 border border-gray-300 text-gray-700 py-3 px-4 rounded-lg hover:bg-gray-50 transition-colors font-medium">
          Print Summary
        </button>
      </div>

      {/* Disclaimer */}
      <div className="mt-6 pt-4 border-t border-gray-200">
        <p className="text-xs text-gray-500 text-center">
          These recommendations are generated based on AI analysis of your test results and general medical guidelines. 
          They are not a substitute for professional medical advice. Please consult with your healthcare provider 
          for personalized treatment recommendations.
        </p>
      </div>
    </div>
  )
}
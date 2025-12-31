'use client'

import { ExclamationTriangleIcon, CheckCircleIcon, InformationCircleIcon } from '@heroicons/react/24/outline'

interface Analysis {
  severity: 'low' | 'moderate' | 'high' | 'severe'
  overallScore: number
  miteAllergens: Record<string, { 
    level: string; 
    severity: string;
    numericValue?: number;
    levelNumber?: number;
  }>
  recommendations: string[]
}

interface ReportViewerProps {
  analysis: Analysis
}

export function ReportViewer({ analysis }: ReportViewerProps) {
  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'low':
        return 'text-green-800 bg-green-100 border-green-200'
      case 'moderate':
        return 'text-yellow-800 bg-yellow-100 border-yellow-200'
      case 'high':
        return 'text-orange-800 bg-orange-100 border-orange-200'
      case 'severe':
        return 'text-red-800 bg-red-100 border-red-200'
      default:
        return 'text-gray-800 bg-gray-100 border-gray-200'
    }
  }

  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case 'low':
        return <CheckCircleIcon className="h-5 w-5 text-green-600" />
      case 'moderate':
        return <InformationCircleIcon className="h-5 w-5 text-yellow-600" />
      case 'high':
      case 'severe':
        return <ExclamationTriangleIcon className="h-5 w-5 text-red-600" />
      default:
        return <InformationCircleIcon className="h-5 w-5 text-gray-600" />
    }
  }

  const getScoreColor = (score: number) => {
    if (score <= 3) return 'text-green-600'
    if (score <= 6) return 'text-yellow-600'
    if (score <= 8) return 'text-orange-600'
    return 'text-red-600'
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-2xl font-semibold mb-6">Analysis Results</h2>
      
      {/* Overall Severity */}
      <div className="mb-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-medium">Overall Severity</h3>
          <div className={`flex items-center space-x-2 px-3 py-1 rounded-full border ${getSeverityColor(analysis.severity)}`}>
            {getSeverityIcon(analysis.severity)}
            <span className="font-medium capitalize">{analysis.severity}</span>
          </div>
        </div>
        
        <div className="flex items-center space-x-4">
          <div className="flex-1">
            <div className="flex justify-between text-sm mb-1">
              <span>Severity Score</span>
              <span className={`font-medium ${getScoreColor(analysis.overallScore)}`}>
                {analysis.overallScore}/10
              </span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className={`h-2 rounded-full ${
                  analysis.overallScore <= 3 ? 'bg-green-500' :
                  analysis.overallScore <= 6 ? 'bg-yellow-500' :
                  analysis.overallScore <= 8 ? 'bg-orange-500' : 'bg-red-500'
                }`}
                style={{ width: `${(analysis.overallScore / 10) * 100}%` }}
              />
            </div>
          </div>
        </div>
      </div>

      {/* Allergen Levels */}
      <div className="mb-6">
        <h3 className="text-lg font-medium mb-4">Allergen Levels</h3>
        <div className="space-y-3">
          {Object.entries(analysis.miteAllergens).map(([allergen, data]) => (
            <div key={allergen} className="border border-gray-200 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <div>
                  <h4 className="font-medium text-gray-900">{allergen}</h4>
                  <p className="text-sm text-gray-600">Level: {data.level}</p>
                  {data.numericValue && (
                    <p className="text-xs text-gray-500">
                      Numeric value: {data.numericValue} {data.levelNumber ? `(Level ${data.levelNumber})` : ''}
                    </p>
                  )}
                </div>
                <div className={`flex items-center space-x-2 px-2 py-1 rounded-full border text-sm ${getSeverityColor(data.severity)}`}>
                  {getSeverityIcon(data.severity)}
                  <span className="capitalize">{data.severity}</span>
                </div>
              </div>
              
              <div className="text-xs text-gray-500">
                {allergen.includes('Der p 1') && 'Major allergen protein found in dust mite feces'}
                {allergen.includes('Der p 2') && 'Major allergen protein found in dust mite bodies'}
                {allergen.includes('鸡蛋') && 'Egg allergen - common food allergy'}
                {allergen.includes('牛奶') && 'Milk allergen - common food allergy'}
                {allergen.includes('小麦') && 'Wheat allergen - gluten-related'}
                {allergen.includes('大豆') && 'Soy allergen - legume family'}
                {allergen.includes('蘑菇') && 'Mushroom allergen - fungal allergen'}
                {allergen.includes('dust mites') && 'House dust mite allergen'}
                {allergen.includes('mold') && 'Mold spore allergen'}
                {allergen.includes('pet dander') && 'Animal dander allergen'}
                {allergen.includes('pollen') && 'Environmental pollen allergen'}
                {allergen.includes('food allergen') && 'Food-related allergen'}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Quick Recommendations */}
      <div>
        <h3 className="text-lg font-medium mb-4">Immediate Recommendations</h3>
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <ul className="space-y-2">
            {analysis.recommendations.map((recommendation, index) => (
              <li key={index} className="flex items-start space-x-2">
                <CheckCircleIcon className="h-5 w-5 text-blue-600 mt-0.5 flex-shrink-0" />
                <span className="text-blue-800">{recommendation}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Reference Information */}
      <div className="mt-6 pt-4 border-t border-gray-200">
        <p className="text-xs text-gray-500">
          * Results are based on AI analysis of your test report. Please consult with your healthcare provider for medical advice.
        </p>
      </div>
    </div>
  )
}
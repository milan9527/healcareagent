'use client'

import { useState } from 'react'
import { useAuth } from '@/components/auth/AuthProvider'
import { FileUpload } from '@/components/upload/FileUpload'
import { ReportViewer } from '@/components/reports/ReportViewer'
import { CartoonDisplay } from '@/components/cartoons/CartoonDisplay'
import { SolutionPresentation } from '@/components/solutions/SolutionPresentation'
import { LoadingSpinner } from '@/components/ui/LoadingSpinner'
import { ErrorMessage } from '@/components/ui/ErrorMessage'
import { agentCoreAPI } from '@/lib/agentcore-api'

interface AnalysisResult {
  reportId: string
  analysis: any
  cartoon: any
  solutions: any[]
}

export default function Home() {
  const { user, isLoading } = useAuth()
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null)
  const [currentStep, setCurrentStep] = useState<'upload' | 'processing' | 'results'>('upload')
  const [error, setError] = useState<string | null>(null)

  const handleFileUpload = async (file: File) => {
    try {
      setCurrentStep('processing')
      setError(null)
      
      console.log('Uploading file to AgentCore:', file.name, file.type, file.size)
      
      // Call real AgentCore API for analysis
      const result = await agentCoreAPI.analyzeAllergenReport(file, user?.email)
      
      console.log('AgentCore analysis result:', result)
      
      const analysisResult: AnalysisResult = {
        reportId: result.reportId,
        analysis: result.analysis,
        cartoon: result.cartoon,
        solutions: result.solutions
      }
      
      setAnalysisResult(analysisResult)
      setCurrentStep('results')
      
    } catch (err: any) {
      console.error('File upload error:', err)
      setError(err.message || 'Failed to process your allergen report. Please try again.')
      setCurrentStep('upload')
    }
  }

  const handleStartOver = () => {
    setAnalysisResult(null)
    setCurrentStep('upload')
    setError(null)
  }

  if (isLoading) {
    return (
      <div className="flex justify-center items-center min-h-screen">
        <LoadingSpinner size="large" />
      </div>
    )
  }

  if (!user) {
    return (
      <div className="text-center py-12">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          Welcome to Smart Allergen Cartoonizer
        </h1>
        <p className="text-xl text-gray-600 mb-8">
          AI-powered allergen analysis with personalized cartoon visualizations
        </p>
        <p className="text-gray-500">
          Please sign in to upload your allergen test results and get personalized insights.
        </p>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          Smart Allergen Cartoonizer
        </h1>
        <p className="text-xl text-gray-600">
          Upload your allergen test results for AI-powered analysis and personalized insights
        </p>
      </div>

      {error && (
        <div className="mb-6">
          <ErrorMessage message={error} onDismiss={() => setError(null)} />
        </div>
      )}

      {currentStep === 'upload' && (
        <div className="space-y-6">
          <FileUpload onFileUpload={handleFileUpload} />
          
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-semibold mb-4">How it works</h2>
            <div className="grid md:grid-cols-3 gap-6">
              <div className="text-center">
                <div className="w-12 h-12 bg-primary-500 text-white rounded-full flex items-center justify-center mx-auto mb-3">
                  1
                </div>
                <h3 className="font-semibold mb-2">Upload Report</h3>
                <p className="text-gray-600 text-sm">
                  Upload your allergen test results (PDF, JPG, or PNG)
                </p>
              </div>
              <div className="text-center">
                <div className="w-12 h-12 bg-primary-500 text-white rounded-full flex items-center justify-center mx-auto mb-3">
                  2
                </div>
                <h3 className="font-semibold mb-2">AI Analysis</h3>
                <p className="text-gray-600 text-sm">
                  Our AI analyzes your results and generates insights
                </p>
              </div>
              <div className="text-center">
                <div className="w-12 h-12 bg-primary-500 text-white rounded-full flex items-center justify-center mx-auto mb-3">
                  3
                </div>
                <h3 className="font-semibold mb-2">Get Solutions</h3>
                <p className="text-gray-600 text-sm">
                  Receive personalized recommendations and cartoon visualizations
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {currentStep === 'processing' && (
        <div className="text-center py-12">
          <LoadingSpinner size="large" />
          <h2 className="text-2xl font-semibold mt-6 mb-4">Analyzing Your Report</h2>
          <p className="text-gray-600">
            Our AI is processing your allergen test results. This may take a few moments...
          </p>
        </div>
      )}

      {currentStep === 'results' && analysisResult && (
        <div className="space-y-8">
          <div className="flex justify-between items-center">
            <h2 className="text-3xl font-bold text-gray-900">Your Analysis Results</h2>
            <button
              onClick={handleStartOver}
              className="px-4 py-2 bg-gray-500 text-white rounded-lg hover:bg-gray-600 transition-colors"
            >
              Upload New Report
            </button>
          </div>

          {analysisResult.analysis?.isNonMedical || 
           analysisResult.analysis?.severity === 'none' ||
           (typeof analysisResult.analysis === 'string' && 
            analysisResult.analysis.toLowerCase().includes('no allergy test results detected')) ? (
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
              <div className="flex items-center space-x-3 mb-4">
                <div className="flex-shrink-0">
                  <svg className="h-8 w-8 text-blue-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <div>
                  <h3 className="text-lg font-medium text-blue-900">File Processed Successfully</h3>
                  <p className="text-blue-700 mt-1">
                    {analysisResult.analysis?.message || 
                     (typeof analysisResult.analysis === 'string' ? analysisResult.analysis : 
                      'No allergy test results detected in this image. Please upload a medical allergy test report for analysis.')}
                  </p>
                </div>
              </div>
              <div className="mt-4 text-sm text-blue-600">
                <p>To get allergy analysis and recommendations, please upload a medical allergy test report that contains:</p>
                <ul className="list-disc list-inside mt-2 space-y-1">
                  <li>Hospital or clinic header</li>
                  <li>Patient information</li>
                  <li>Allergen test results with numerical values</li>
                  <li>Reference ranges or normal values</li>
                </ul>
              </div>
            </div>
          ) : (
            <>
              <ReportViewer analysis={analysisResult.analysis} />
              <CartoonDisplay cartoon={analysisResult.cartoon} />
              <SolutionPresentation solutions={analysisResult.solutions} />
            </>
          )}
        </div>
      )}
    </div>
  )
}
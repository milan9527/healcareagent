import { NextResponse } from 'next/server'

export async function GET() {
  try {
    // Basic health check - verify the application is running
    const healthStatus = {
      status: 'healthy',
      timestamp: new Date().toISOString(),
      service: 'patient-frontend',
      version: process.env.npm_package_version || '1.0.0',
      uptime: process.uptime(),
      environment: process.env.NODE_ENV || 'development'
    }

    return NextResponse.json(healthStatus, { status: 200 })
  } catch (error) {
    console.error('Health check failed:', error)
    
    const errorStatus = {
      status: 'unhealthy',
      timestamp: new Date().toISOString(),
      service: 'patient-frontend',
      error: error instanceof Error ? error.message : 'Unknown error'
    }

    return NextResponse.json(errorStatus, { status: 503 })
  }
}
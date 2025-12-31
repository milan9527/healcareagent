/**
 * API Route to proxy requests to AgentCore Backend Service
 * This allows the frontend to communicate with the deployed AgentCore agent via ALB
 */

import { NextRequest, NextResponse } from 'next/server'

// Get backend URL from environment or use ALB endpoint
const BACKEND_URL = process.env.AGENTCORE_BACKEND_URL || 'http://sac-prod-alb-959894510.us-west-2.elb.amazonaws.com'

export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    
    // Validate request
    if (!body.prompt) {
      return NextResponse.json(
        { error: 'Missing prompt in request' },
        { status: 400 }
      )
    }

    // Prepare payload for backend
    const payload = {
      prompt: body.prompt,
      session_id: body.session_id || 'frontend_session',
      user_id: body.user_id || 'frontend_user',
      file_upload: body.file_upload ? {
        filename: body.file_upload.name,
        content_type: body.file_upload.type,
        content: body.file_upload.data
      } : undefined
    }

    console.log('Proxying request to backend:', `${BACKEND_URL}/invocations`)
    console.log('Payload preview:', JSON.stringify(payload).substring(0, 200) + '...')
    
    if (body.file_upload) {
      console.log('File upload details:', {
        name: body.file_upload.name,
        type: body.file_upload.type,
        dataLength: body.file_upload.data?.length || 0
      })
    }
    
    // Forward request to backend service
    const backendResponse = await fetch(`${BACKEND_URL}/invocations`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'User-Agent': 'Smart-Allergen-Cartoonizer-Frontend/1.0'
      },
      body: JSON.stringify(payload),
      // Add timeout for the request
      signal: AbortSignal.timeout(60000) // 60 second timeout
    })

    if (!backendResponse.ok) {
      const errorText = await backendResponse.text()
      console.error('Backend response error:', {
        status: backendResponse.status,
        statusText: backendResponse.statusText,
        body: errorText
      })
      
      throw new Error(`Backend returned ${backendResponse.status}: ${backendResponse.statusText}`)
    }

    const agentResponse = await backendResponse.json()
    console.log('Backend response received:', JSON.stringify(agentResponse).substring(0, 200) + '...')
    
    // Transform response to match frontend expectations
    const transformedResponse = {
      result: agentResponse.result || 'No response received',
      actions: agentResponse.actions || [],
      session_data: {
        session_id: agentResponse.session_id || body.session_id,
        user_id: body.user_id || 'frontend_user',
        authenticated: true,
        conversation_context: agentResponse.conversation_context || {}
      },
      data: {
        analysis: agentResponse.analysis,
        cartoon: agentResponse.cartoon,
        solution: agentResponse.solution
      },
      status: agentResponse.status || 'success',
      agent: agentResponse.agent || 'smart-allergen-cartoonizer',
      timestamp: agentResponse.timestamp || new Date().toISOString()
    }

    return NextResponse.json(transformedResponse)

  } catch (error) {
    console.error('AgentCore API Proxy Error:', error)
    
    // Provide more specific error messages
    let errorMessage = 'Unknown error occurred'
    if (error instanceof Error) {
      if (error.name === 'AbortError') {
        errorMessage = 'Request timeout - backend service took too long to respond (60s limit)'
      } else if (error.message.includes('fetch')) {
        errorMessage = 'Failed to connect to backend service - please check network connectivity'
      } else {
        errorMessage = error.message
      }
    }
    
    return NextResponse.json(
      { 
        error: `AgentCore backend request failed: ${errorMessage}`,
        result: 'I apologize, but I encountered an error processing your request. Please try again.',
        status: 'error'
      },
      { status: 500 }
    )
  }
}

export async function GET() {
  return NextResponse.json({
    message: 'AgentCore API Proxy',
    status: 'ready',
    agent: 'smart-allergen-cartoonizer'
  })
}
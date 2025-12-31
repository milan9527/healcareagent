'use client'

import React, { createContext, useContext, useEffect, useState } from 'react'
import { Amplify } from 'aws-amplify'
import { getCurrentUser, signOut, AuthUser, fetchAuthSession } from 'aws-amplify/auth'

// Mock mode configuration
const isMockMode = process.env.NEXT_PUBLIC_MOCK_MODE === 'true'

// Configure Amplify (only if not in mock mode)
if (!isMockMode) {
  const awsConfig = {
    Auth: {
      Cognito: {
        userPoolId: process.env.NEXT_PUBLIC_COGNITO_USER_POOL_ID!,
        userPoolClientId: process.env.NEXT_PUBLIC_COGNITO_USER_POOL_CLIENT_ID!,
      }
    }
  }
  
  // Add region if available
  const region = process.env.NEXT_PUBLIC_COGNITO_REGION || process.env.NEXT_PUBLIC_AWS_REGION
  if (region) {
    (awsConfig as any).region = region
  }
  
  Amplify.configure(awsConfig)
}

interface AuthContextType {
  user: AuthUser | null
  isLoading: boolean
  isAdmin: boolean
  signOut: () => Promise<void>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isAdmin, setIsAdmin] = useState(false)

  useEffect(() => {
    checkAuthState()
  }, [])

  const checkAuthState = async () => {
    try {
      if (isMockMode) {
        // Mock admin user for development
        const mockUser = {
          username: 'admin_user',
          userId: 'admin_123',
          signInDetails: {
            loginId: 'admin@example.com',
            authFlowType: 'USER_SRP_AUTH'
          },
          attributes: {
            email: 'admin@example.com',
            'custom:user_type': 'administrator',
            given_name: 'Admin',
            family_name: 'User'
          },
          user_type: 'administrator'
        } as AuthUser
        
        setUser(mockUser)
        setIsAdmin(true)
      } else {
        const currentUser = await getCurrentUser()
        setUser(currentUser)
        
        // Check if user is admin by checking Cognito groups
        const adminStatus = await checkAdminStatus()
        setIsAdmin(adminStatus)
      }
    } catch (error) {
      console.log('No authenticated user:', error)
      setUser(null)
      setIsAdmin(false)
    } finally {
      setIsLoading(false)
    }
  }

  const checkAdminStatus = async (): Promise<boolean> => {
    try {
      const session = await fetchAuthSession()
      const accessToken = session.tokens?.accessToken
      
      if (accessToken) {
        // Check if user has 'administrators' group in their token
        const payload = accessToken.payload
        const groups = payload['cognito:groups'] as string[] || []
        return groups.includes('administrators')
      }
      
      return false
    } catch (error) {
      console.error('Error checking admin status:', error)
      return false
    }
  }

  const handleSignOut = async () => {
    try {
      if (!isMockMode) {
        await signOut()
      }
      setUser(null)
      setIsAdmin(false)
    } catch (error) {
      console.error('Error signing out:', error)
    }
  }

  const value = {
    user,
    isLoading,
    isAdmin,
    signOut: handleSignOut
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
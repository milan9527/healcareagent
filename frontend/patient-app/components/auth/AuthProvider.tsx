'use client'

import React, { createContext, useContext, useEffect, useState } from 'react'
import { Amplify } from 'aws-amplify'
import { getCurrentUser, signIn, signOut, signUp, confirmSignUp } from 'aws-amplify/auth'

interface User {
  username: string
  email: string
  userType: string
}

interface AuthContextType {
  user: User | null
  isLoading: boolean
  signIn: (email: string, password: string) => Promise<void>
  signUp: (email: string, password: string) => Promise<void>
  confirmSignUp: (email: string, code: string) => Promise<void>
  signOut: () => Promise<void>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [amplifyConfigured, setAmplifyConfigured] = useState(false)

  useEffect(() => {
    // Configure Amplify when component mounts
    const configureAmplify = () => {
      if (process.env.NEXT_PUBLIC_MOCK_MODE === 'true') {
        console.log('🔧 Mock mode enabled - skipping Amplify configuration')
        setAmplifyConfigured(true)
        return
      }

      const userPoolId = process.env.NEXT_PUBLIC_COGNITO_USER_POOL_ID
      const userPoolClientId = process.env.NEXT_PUBLIC_COGNITO_USER_POOL_CLIENT_ID
      const region = process.env.NEXT_PUBLIC_COGNITO_REGION

      console.log('🔧 Configuring Amplify with:', {
        userPoolId,
        userPoolClientId,
        region,
        mockMode: process.env.NEXT_PUBLIC_MOCK_MODE
      })

      if (!userPoolId || !userPoolClientId) {
        console.error('❌ Missing Cognito configuration:', {
          userPoolId: !!userPoolId,
          userPoolClientId: !!userPoolClientId
        })
        return
      }

      const amplifyConfig = {
        Auth: {
          Cognito: {
            userPoolId,
            userPoolClientId,
            region: region || 'us-west-2',
          }
        }
      }

      try {
        Amplify.configure(amplifyConfig)
        console.log('✅ Amplify configured successfully')
        setAmplifyConfigured(true)
      } catch (error) {
        console.error('❌ Failed to configure Amplify:', error)
      }
    }

    configureAmplify()
  }, [])

  useEffect(() => {
    if (amplifyConfigured) {
      checkAuthState()
    }
  }, [amplifyConfigured])

  const checkAuthState = async () => {
    try {
      if (process.env.NEXT_PUBLIC_MOCK_MODE === 'true') {
        // Mock user for development
        setUser({
          username: 'mock_user',
          email: 'mock_user@example.com',
          userType: 'patient'
        })
      } else {
        const currentUser = await getCurrentUser()
        setUser({
          username: currentUser.username,
          email: currentUser.signInDetails?.loginId || '',
          userType: 'patient'
        })
      }
    } catch (error) {
      setUser(null)
    } finally {
      setIsLoading(false)
    }
  }

  const handleSignIn = async (email: string, password: string) => {
    if (process.env.NEXT_PUBLIC_MOCK_MODE === 'true') {
      // Mock sign in
      setUser({
        username: 'mock_user',
        email: email,
        userType: 'patient'
      })
      return
    }

    const result = await signIn({ username: email, password })
    if (result.isSignedIn) {
      await checkAuthState()
    }
  }

  const handleSignUp = async (email: string, password: string) => {
    if (process.env.NEXT_PUBLIC_MOCK_MODE === 'true') {
      // Mock sign up - just return success
      return
    }

    await signUp({
      username: email,
      password,
      options: {
        userAttributes: {
          email,
        }
      }
    })
  }

  const handleConfirmSignUp = async (email: string, code: string) => {
    if (process.env.NEXT_PUBLIC_MOCK_MODE === 'true') {
      // Mock confirmation
      setUser({
        username: 'mock_user',
        email: email,
        userType: 'patient'
      })
      return
    }

    await confirmSignUp({ username: email, confirmationCode: code })
    await checkAuthState()
  }

  const handleSignOut = async () => {
    if (process.env.NEXT_PUBLIC_MOCK_MODE === 'true') {
      setUser(null)
      return
    }

    await signOut()
    setUser(null)
  }

  const value = {
    user,
    isLoading,
    signIn: handleSignIn,
    signUp: handleSignUp,
    confirmSignUp: handleConfirmSignUp,
    signOut: handleSignOut,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
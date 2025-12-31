"""
JWT token validation for Cognito tokens.
"""

import os
import json
import logging
from typing import Dict, Any, Optional
import jwt
import requests
from jwt.algorithms import RSAAlgorithm
from functools import lru_cache

logger = logging.getLogger(__name__)


class TokenValidator:
    """JWT token validator for Cognito tokens."""
    
    def __init__(self, 
                 user_pool_id: Optional[str] = None,
                 region: str = "us-west-2"):
        """
        Initialize token validator.
        
        Args:
            user_pool_id: Cognito User Pool ID
            region: AWS region
        """
        self.user_pool_id = user_pool_id or os.getenv("COGNITO_USER_POOL_ID")
        self.region = region
        
        if not self.user_pool_id:
            logger.warning("Cognito User Pool ID not configured. Using mock mode for local development.")
            self.mock_mode = True
        else:
            self.mock_mode = False
            self.jwks_url = f"https://cognito-idp.{region}.amazonaws.com/{self.user_pool_id}/.well-known/jwks.json"
            self.issuer = f"https://cognito-idp.{region}.amazonaws.com/{self.user_pool_id}"
    
    @lru_cache(maxsize=10)
    def _get_jwks(self) -> Dict[str, Any]:
        """Get JSON Web Key Set from Cognito."""
        if self.mock_mode:
            return {"keys": []}
        
        try:
            response = requests.get(self.jwks_url, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching JWKS: {str(e)}")
            return {"keys": []}
    
    def _get_public_key(self, token_header: Dict[str, Any]) -> Optional[str]:
        """Get public key for token verification."""
        if self.mock_mode:
            return None
        
        kid = token_header.get('kid')
        if not kid:
            return None
        
        jwks = self._get_jwks()
        
        for key in jwks.get('keys', []):
            if key.get('kid') == kid:
                return RSAAlgorithm.from_jwk(json.dumps(key))
        
        return None
    
    def validate_token(self, token: str, token_use: str = "access") -> Dict[str, Any]:
        """
        Validate JWT token from Cognito.
        
        Args:
            token: JWT token to validate
            token_use: Token type ("access" or "id")
            
        Returns:
            Validation result with decoded claims
        """
        if self.mock_mode:
            return self._mock_validate_token(token, token_use)
        
        try:
            # Decode header without verification to get key ID
            unverified_header = jwt.get_unverified_header(token)
            
            # Get public key
            public_key = self._get_public_key(unverified_header)
            if not public_key:
                return {
                    'valid': False,
                    'error': 'Unable to find matching public key'
                }
            
            # Verify and decode token
            decoded_token = jwt.decode(
                token,
                public_key,
                algorithms=['RS256'],
                issuer=self.issuer,
                options={
                    'verify_exp': True,
                    'verify_aud': False  # Access tokens don't have audience
                }
            )
            
            # Validate token use
            if decoded_token.get('token_use') != token_use:
                return {
                    'valid': False,
                    'error': f'Token use mismatch. Expected {token_use}, got {decoded_token.get("token_use")}'
                }
            
            logger.debug(f"Token validated successfully for user: {decoded_token.get('username', 'unknown')}")
            
            return {
                'valid': True,
                'claims': decoded_token,
                'username': decoded_token.get('username'),
                'user_type': self._extract_user_type(decoded_token),
                'groups': decoded_token.get('cognito:groups', [])
            }
            
        except jwt.ExpiredSignatureError:
            logger.warning("Token has expired")
            return {
                'valid': False,
                'error': 'Token has expired'
            }
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid token: {str(e)}")
            return {
                'valid': False,
                'error': f'Invalid token: {str(e)}'
            }
        except Exception as e:
            logger.error(f"Unexpected error validating token: {str(e)}")
            return {
                'valid': False,
                'error': f'Token validation error: {str(e)}'
            }
    
    def _extract_user_type(self, claims: Dict[str, Any]) -> str:
        """Extract user type from token claims."""
        # Try custom attribute first
        custom_user_type = claims.get('custom:user_type')
        if custom_user_type:
            return custom_user_type
        
        # Try groups
        groups = claims.get('cognito:groups', [])
        if 'administrators' in groups:
            return 'administrator'
        elif 'patients' in groups:
            return 'patient'
        
        # Default to patient
        return 'patient'
    
    def _mock_validate_token(self, token: str, token_use: str) -> Dict[str, Any]:
        """Mock token validation for local development."""
        logger.info(f"MOCK: Validating {token_use} token: {token[:20]}...")
        
        # Extract mock user info from token
        if "mock_access_token" in token or "mock_id_token" in token:
            username = token.split('_')[-1] if '_' in token else "mock_user"
            
            return {
                'valid': True,
                'claims': {
                    'username': f"{username}@example.com",
                    'token_use': token_use,
                    'custom:user_type': 'patient',
                    'cognito:groups': ['patients'],
                    'exp': 9999999999  # Far future
                },
                'username': f"{username}@example.com",
                'user_type': 'patient',
                'groups': ['patients']
            }
        
        return {
            'valid': False,
            'error': 'Invalid mock token format'
        }
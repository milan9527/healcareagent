"""
Authentication middleware and decorators for FastAPI and AgentCore.
"""

import logging
from typing import Dict, Any, Optional, Callable, List
from functools import wraps
from fastapi import HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from .token_validator import TokenValidator

logger = logging.getLogger(__name__)

# Initialize token validator
token_validator = TokenValidator()

# HTTP Bearer token scheme
security = HTTPBearer()


class AuthMiddleware:
    """Authentication middleware for FastAPI applications."""
    
    def __init__(self, token_validator: TokenValidator):
        self.token_validator = token_validator
    
    async def __call__(self, request: Request, call_next):
        """Process authentication for incoming requests."""
        # Skip authentication for health check and public endpoints
        if request.url.path in ["/", "/health", "/ping"]:
            response = await call_next(request)
            return response
        
        # Extract token from Authorization header
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            # For development, allow requests without auth
            if token_validator.mock_mode:
                logger.info("MOCK: Allowing request without authentication")
                response = await call_next(request)
                return response
            else:
                raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
        
        token = auth_header.split(" ")[1]
        
        # Validate token
        validation_result = self.token_validator.validate_token(token, "access")
        
        if not validation_result['valid']:
            raise HTTPException(status_code=401, detail=validation_result['error'])
        
        # Add user info to request state
        request.state.user = {
            'username': validation_result['username'],
            'user_type': validation_result['user_type'],
            'groups': validation_result['groups'],
            'claims': validation_result['claims']
        }
        
        response = await call_next(request)
        return response


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:
    """
    FastAPI dependency to get current authenticated user.
    
    Returns:
        User information dictionary
    """
    if not credentials:
        raise HTTPException(status_code=401, detail="Missing authorization credentials")
    
    token = credentials.credentials
    validation_result = token_validator.validate_token(token, "access")
    
    if not validation_result['valid']:
        raise HTTPException(status_code=401, detail=validation_result['error'])
    
    return {
        'username': validation_result['username'],
        'user_type': validation_result['user_type'],
        'groups': validation_result['groups'],
        'claims': validation_result['claims']
    }


def get_current_user_optional(request: Request) -> Optional[Dict[str, Any]]:
    """
    FastAPI dependency to get current user if authenticated, None otherwise.
    
    Returns:
        User information dictionary or None
    """
    try:
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return None
        
        token = auth_header.split(" ")[1]
        validation_result = token_validator.validate_token(token, "access")
        
        if not validation_result['valid']:
            return None
        
        return {
            'username': validation_result['username'],
            'user_type': validation_result['user_type'],
            'groups': validation_result['groups'],
            'claims': validation_result['claims']
        }
    except Exception:
        return None


def require_auth(func: Callable) -> Callable:
    """
    Decorator to require authentication for a function.
    
    Args:
        func: Function to protect
        
    Returns:
        Decorated function
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        # For AgentCore functions, check if user info is in kwargs
        user_info = kwargs.get('user_info')
        if not user_info:
            raise HTTPException(status_code=401, detail="Authentication required")
        
        return func(*args, **kwargs)
    
    return wrapper


def require_role(allowed_roles: List[str]) -> Callable:
    """
    Decorator to require specific roles for a function.
    
    Args:
        allowed_roles: List of allowed user types/roles
        
    Returns:
        Decorator function
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # For AgentCore functions, check if user info is in kwargs
            user_info = kwargs.get('user_info')
            if not user_info:
                raise HTTPException(status_code=401, detail="Authentication required")
            
            user_type = user_info.get('user_type')
            if user_type not in allowed_roles:
                raise HTTPException(
                    status_code=403, 
                    detail=f"Access denied. Required roles: {allowed_roles}, user role: {user_type}"
                )
            
            return func(*args, **kwargs)
        
        return wrapper
    return decorator


def require_admin(func: Callable) -> Callable:
    """
    Decorator to require administrator role.
    
    Args:
        func: Function to protect
        
    Returns:
        Decorated function
    """
    return require_role(['administrator'])(func)


def require_patient_or_admin(func: Callable) -> Callable:
    """
    Decorator to require patient or administrator role.
    
    Args:
        func: Function to protect
        
    Returns:
        Decorated function
    """
    return require_role(['patient', 'administrator'])(func)


class AgentCoreAuthMixin:
    """Mixin class for AgentCore agents to handle authentication."""
    
    def __init__(self):
        self.token_validator = TokenValidator()
    
    def authenticate_request(self, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Authenticate AgentCore request payload.
        
        Args:
            payload: Request payload containing auth token
            
        Returns:
            User information if authenticated, None otherwise
        """
        # Extract token from payload
        auth_token = payload.get('auth_token') or payload.get('access_token')
        
        if not auth_token:
            if self.token_validator.mock_mode:
                logger.info("MOCK: AgentCore request without authentication")
                return {
                    'username': 'mock_user@example.com',
                    'user_type': 'patient',
                    'groups': ['patients'],
                    'claims': {}
                }
            return None
        
        # Validate token
        validation_result = self.token_validator.validate_token(auth_token, "access")
        
        if not validation_result['valid']:
            logger.warning(f"AgentCore authentication failed: {validation_result['error']}")
            return None
        
        return {
            'username': validation_result['username'],
            'user_type': validation_result['user_type'],
            'groups': validation_result['groups'],
            'claims': validation_result['claims']
        }
    
    def require_authentication(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Require authentication for AgentCore request.
        
        Args:
            payload: Request payload
            
        Returns:
            User information
            
        Raises:
            Exception: If authentication fails
        """
        user_info = self.authenticate_request(payload)
        if not user_info:
            raise Exception("Authentication required")
        
        return user_info
    
    def require_role_access(self, payload: Dict[str, Any], allowed_roles: List[str]) -> Dict[str, Any]:
        """
        Require specific role access for AgentCore request.
        
        Args:
            payload: Request payload
            allowed_roles: List of allowed user types
            
        Returns:
            User information
            
        Raises:
            Exception: If authentication or authorization fails
        """
        user_info = self.require_authentication(payload)
        
        user_type = user_info.get('user_type')
        if user_type not in allowed_roles:
            raise Exception(f"Access denied. Required roles: {allowed_roles}, user role: {user_type}")
        
        return user_info
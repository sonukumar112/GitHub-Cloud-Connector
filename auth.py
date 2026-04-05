"""
OAuth 2.0 Authentication for GitHub
Handles the complete OAuth flow
"""
import httpx
from typing import Optional, Dict, Any
from config import settings


class GitHubOAuth:
    """Handles GitHub OAuth 2.0 authentication flow"""
    
    def __init__(self):
        self.client_id = settings.GITHUB_CLIENT_ID
        self.client_secret = settings.GITHUB_CLIENT_SECRET
        self.redirect_uri = settings.GITHUB_REDIRECT_URI
        self.auth_base = settings.GITHUB_AUTH_BASE
        self.api_base = settings.GITHUB_API_BASE
    
    def get_authorization_url(self, scopes: list[str] = None, state: str = None) -> str:
        """
        Generate the GitHub authorization URL for user to visit
        
        Args:
            scopes: List of OAuth scopes (default: repo, user)
            state: State parameter for CSRF protection
        
        Returns:
            Authorization URL for GitHub
        """
        if scopes is None:
            scopes = ["repo", "user"]
        
        scope_string = " ".join(scopes)
        
        auth_url = (
            f"{self.auth_base}/authorize?"
            f"client_id={self.client_id}&"
            f"redirect_uri={self.redirect_uri}&"
            f"scope={scope_string}"
        )
        
        if state:
            auth_url += f"&state={state}"
        
        return auth_url
    
    async def get_access_token(self, code: str) -> Dict[str, Any]:
        """
        Exchange authorization code for access token
        
        Args:
            code: Authorization code from GitHub callback
        
        Returns:
            Dictionary containing access_token and token information
        
        Raises:
            ValueError: If token exchange fails
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.auth_base}/access_token",
                params={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "code": code,
                    "redirect_uri": self.redirect_uri,
                },
                headers={"Accept": "application/json"}
            )
        
        if response.status_code != 200:
            raise ValueError(f"Failed to get access token: {response.text}")
        
        return response.json()
    
    async def get_user_info(self, access_token: str) -> Dict[str, Any]:
        """
        Get authenticated user information
        
        Args:
            access_token: GitHub OAuth access token
        
        Returns:
            User information from GitHub
        
        Raises:
            ValueError: If user info retrieval fails
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.api_base}/user",
                headers={"Authorization": f"Bearer {access_token}"}
            )
        
        if response.status_code != 200:
            raise ValueError(f"Failed to get user info: {response.text}")
        
        return response.json()

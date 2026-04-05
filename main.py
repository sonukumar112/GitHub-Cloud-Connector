"""
GitHub Cloud Connector - FastAPI Application
Exposes REST API endpoints for GitHub integration
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from typing import Optional, List
import secrets
from config import settings, Settings
from auth import GitHubOAuth
from github_connector import GitHubConnector

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="A simple cloud connector to GitHub demonstrating OAuth 2.0 authentication and API integration"
)

# Initialize OAuth handler
oauth = GitHubOAuth()

# In-memory store for sessions (in production, use database or cache)
user_sessions = {}


# ============================================================================
# Request/Response Models
# ============================================================================

class IssueCreateRequest(BaseModel):
    """Model for creating a new issue"""
    owner: str
    repo: str
    title: str
    body: Optional[str] = None
    labels: Optional[List[str]] = None


class IssueListRequest(BaseModel):
    """Model for listing issues"""
    owner: str
    repo: str
    state: str = "open"


# ============================================================================
# Health & Info Endpoints
# ============================================================================

@app.get("/", tags=["Info"])
async def root():
    """API root endpoint with basic information"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "documentation": "/docs",
        "endpoints": {
            "auth": "/auth/login",
            "repos": "/repos",
            "issues": "/issues",
            "commits": "/commits",
            "create_issue": "/create-issue"
        }
    }


@app.get("/health", tags=["Info"])
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": settings.APP_NAME}


# ============================================================================
# Authentication Endpoints
# ============================================================================

@app.get("/auth/login", tags=["Authentication"])
async def login():
    """
    Get GitHub OAuth login URL
    Returns the authorization URL that users can visit to login
    """
    try:
        # Generate state parameter for CSRF protection
        state = secrets.token_urlsafe(32)
        user_sessions[state] = {"state": state}
        
        auth_url = oauth.get_authorization_url(state=state)
        return {
            "message": "Click the URL below to authorize with GitHub",
            "auth_url": auth_url,
            "state": state,
            "instructions": "Visit the auth_url in your browser, authorize, and you'll be redirected to /auth/callback"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")


@app.get("/auth/callback", tags=["Authentication"])
async def auth_callback(code: str = Query(...), state: str = Query(...)):
    """
    OAuth callback endpoint
    GitHub redirects here after user authorizes
    """
    try:
        # Verify state parameter
        if state not in user_sessions:
            raise ValueError("Invalid state parameter")
        
        # Exchange code for access token
        token_response = await oauth.get_access_token(code)
        access_token = token_response.get("access_token")
        
        if not access_token:
            raise ValueError("Failed to obtain access token")
        
        # Store access token in session
        user_sessions[state]["access_token"] = access_token
        user_sessions[state]["token_type"] = token_response.get("token_type", "Bearer")
        
        # Get user info
        user_info = await oauth.get_user_info(access_token)
        user_sessions[state]["user"] = user_info
        
        return {
            "message": "Authentication successful",
            "user": {
                "login": user_info.get("login"),
                "name": user_info.get("name"),
                "avatar_url": user_info.get("avatar_url"),
            },
            "state": state,
            "note": "Use the 'state' parameter in Authorization header as: ?state=<state_value>"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Authentication failed: {str(e)}")


# ============================================================================
# Repository Endpoints
# ============================================================================

@app.get("/repos", tags=["Repositories"])
async def get_repos(username: Optional[str] = Query(None), state: str = Query(...)):
    """
    Fetch repositories for authenticated user or specified username
    
    Query Parameters:
    - username: Optional GitHub username (if not provided, uses authenticated user)
    - state: Session state from login/callback
    """
    try:
        # Verify session
        if state not in user_sessions or "access_token" not in user_sessions[state]:
            raise ValueError("Not authenticated. Please login first via /auth/login")
        
        access_token = user_sessions[state]["access_token"]
        connector = GitHubConnector(access_token)
        
        repos = await connector.get_user_repos(username)
        return {
            "success": True,
            "count": len(repos),
            "repositories": repos
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch repositories: {str(e)}")


# ============================================================================
# Issues Endpoints
# ============================================================================

@app.get("/issues", tags=["Issues"])
async def list_issues(
    owner: str = Query(...),
    repo: str = Query(...),
    state: str = Query("open"),
    session_state: str = Query(...)
):
    """
    List issues from a repository
    
    Query Parameters:
    - owner: Repository owner/organization
    - repo: Repository name
    - state: Issue state (open, closed, all) - default: open
    - session_state: Session state from login/callback
    """
    try:
        # Verify session
        if session_state not in user_sessions or "access_token" not in user_sessions[session_state]:
            raise ValueError("Not authenticated. Please login first via /auth/login")
        
        access_token = user_sessions[session_state]["access_token"]
        connector = GitHubConnector(access_token)
        
        issues = await connector.list_issues(owner, repo, state)
        return {
            "success": True,
            "owner": owner,
            "repo": repo,
            "state": state,
            "count": len(issues),
            "issues": issues
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to list issues: {str(e)}")


@app.post("/create-issue", tags=["Issues"])
async def create_issue(request: IssueCreateRequest, session_state: str = Query(...)):
    """
    Create a new issue in a repository
    
    Request Body:
    - owner: Repository owner/organization
    - repo: Repository name
    - title: Issue title (required)
    - body: Issue description (optional)
    - labels: List of labels (optional)
    
    Query Parameters:
    - session_state: Session state from login/callback
    """
    try:
        # Verify session
        if session_state not in user_sessions or "access_token" not in user_sessions[session_state]:
            raise ValueError("Not authenticated. Please login first via /auth/login")
        
        access_token = user_sessions[session_state]["access_token"]
        connector = GitHubConnector(access_token)
        
        issue = await connector.create_issue(
            owner=request.owner,
            repo=request.repo,
            title=request.title,
            body=request.body,
            labels=request.labels
        )
        
        return {
            "success": True,
            "message": "Issue created successfully",
            "issue": issue
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to create issue: {str(e)}")


# ============================================================================
# Commits Endpoints
# ============================================================================

@app.get("/commits", tags=["Commits"])
async def get_commits(
    owner: str = Query(...),
    repo: str = Query(...),
    branch: str = Query("main"),
    session_state: str = Query(...)
):
    """
    Fetch commits from a repository branch
    
    Query Parameters:
    - owner: Repository owner/organization
    - repo: Repository name
    - branch: Branch name - default: main
    - session_state: Session state from login/callback
    """
    try:
        # Verify session
        if session_state not in user_sessions or "access_token" not in user_sessions[session_state]:
            raise ValueError("Not authenticated. Please login first via /auth/login")
        
        access_token = user_sessions[session_state]["access_token"]
        connector = GitHubConnector(access_token)
        
        commits = await connector.get_commits(owner, repo, branch)
        return {
            "success": True,
            "owner": owner,
            "repo": repo,
            "branch": branch,
            "count": len(commits),
            "commits": commits
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch commits: {str(e)}")


# ============================================================================
# Error Handlers
# ============================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors"""
    return {
        "error": "Internal Server Error",
        "detail": str(exc) if settings.DEBUG else "An unexpected error occurred"
    }

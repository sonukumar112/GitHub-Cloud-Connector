"""
GitHub API Connector
Handles all interactions with GitHub API
"""
import httpx
from typing import List, Dict, Any, Optional
from config import settings


class GitHubConnector:
    """Connector for GitHub API operations"""
    
    def __init__(self, access_token: str):
        """
        Initialize GitHub connector with access token
        
        Args:
            access_token: GitHub OAuth access token or Personal Access Token
        """
        self.access_token = access_token
        self.api_base = settings.GITHUB_API_BASE
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/vnd.github.v3+json"
        }
    
    async def get_user_repos(self, username: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Fetch repositories for authenticated user or specified username
        
        Args:
            username: GitHub username (optional, uses authenticated user if not provided)
        
        Returns:
            List of repository objects
        
        Raises:
            ValueError: If API call fails
        """
        try:
            endpoint = f"{self.api_base}/user/repos" if not username else f"{self.api_base}/users/{username}/repos"
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    endpoint,
                    headers=self.headers,
                    params={"per_page": 30, "sort": "updated"}
                )
            
            if response.status_code != 200:
                raise ValueError(f"Failed to fetch repositories: {response.text}")
            
            repos = response.json()
            return [
                {
                    "name": repo["name"],
                    "url": repo["html_url"],
                    "description": repo["description"],
                    "stars": repo["stargazers_count"],
                    "language": repo["language"],
                    "created_at": repo["created_at"],
                    "updated_at": repo["updated_at"],
                }
                for repo in repos
            ]
        except Exception as e:
            raise ValueError(f"Error fetching repositories: {str(e)}")
    
    async def list_issues(
        self,
        owner: str,
        repo: str,
        state: str = "open"
    ) -> List[Dict[str, Any]]:
        """
        List issues from a repository
        
        Args:
            owner: Repository owner/organization
            repo: Repository name
            state: Issue state - 'open', 'closed', or 'all' (default: 'open')
        
        Returns:
            List of issue objects
        
        Raises:
            ValueError: If API call fails
        """
        try:
            if state not in ["open", "closed", "all"]:
                raise ValueError("State must be 'open', 'closed', or 'all'")
            
            endpoint = f"{self.api_base}/repos/{owner}/{repo}/issues"
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    endpoint,
                    headers=self.headers,
                    params={"state": state, "per_page": 30}
                )
            
            if response.status_code != 200:
                raise ValueError(f"Failed to fetch issues: {response.text}")
            
            issues = response.json()
            return [
                {
                    "number": issue["number"],
                    "title": issue["title"],
                    "state": issue["state"],
                    "url": issue["html_url"],
                    "created_at": issue["created_at"],
                    "updated_at": issue["updated_at"],
                    "author": issue["user"]["login"],
                }
                for issue in issues
            ]
        except Exception as e:
            raise ValueError(f"Error fetching issues: {str(e)}")
    
    async def create_issue(
        self,
        owner: str,
        repo: str,
        title: str,
        body: Optional[str] = None,
        labels: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Create a new issue in a repository
        
        Args:
            owner: Repository owner/organization
            repo: Repository name
            title: Issue title (required)
            body: Issue description (optional)
            labels: List of labels to assign (optional)
        
        Returns:
            Created issue object
        
        Raises:
            ValueError: If issue creation fails
        """
        try:
            if not title or not title.strip():
                raise ValueError("Issue title cannot be empty")
            
            endpoint = f"{self.api_base}/repos/{owner}/{repo}/issues"
            payload = {
                "title": title,
                "body": body or "",
                "labels": labels or []
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    endpoint,
                    headers=self.headers,
                    json=payload
                )
            
            if response.status_code != 201:
                raise ValueError(f"Failed to create issue: {response.text}")
            
            issue = response.json()
            return {
                "number": issue["number"],
                "title": issue["title"],
                "url": issue["html_url"],
                "state": issue["state"],
                "created_at": issue["created_at"],
            }
        except Exception as e:
            raise ValueError(f"Error creating issue: {str(e)}")
    
    async def get_commits(
        self,
        owner: str,
        repo: str,
        branch: str = "main"
    ) -> List[Dict[str, Any]]:
        """
        Fetch commits from a repository branch
        
        Args:
            owner: Repository owner/organization
            repo: Repository name
            branch: Branch name (default: 'main')
        
        Returns:
            List of commit objects
        
        Raises:
            ValueError: If API call fails
        """
        try:
            endpoint = f"{self.api_base}/repos/{owner}/{repo}/commits"
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    endpoint,
                    headers=self.headers,
                    params={"sha": branch, "per_page": 20}
                )
            
            if response.status_code != 200:
                raise ValueError(f"Failed to fetch commits: {response.text}")
            
            commits = response.json()
            return [
                {
                    "sha": commit["sha"][:7],
                    "message": commit["commit"]["message"].split("\n")[0],
                    "author": commit["commit"]["author"]["name"],
                    "date": commit["commit"]["author"]["date"],
                    "url": commit["html_url"],
                }
                for commit in commits
            ]
        except Exception as e:
            raise ValueError(f"Error fetching commits: {str(e)}")

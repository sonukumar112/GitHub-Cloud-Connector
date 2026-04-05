# GitHub Cloud Connector

A professional-grade REST API connector for GitHub that demonstrates OAuth 2.0 authentication, secure API integration, and clean application architecture.

## Features

✨ **OAuth 2.0 Authentication** - Industry-standard secure authentication flow  
🔒 **Secure Token Handling** - Environment-based configuration, no hardcoded secrets  
🚀 **Multiple API Actions** - Repositories, Issues, and Commits management  
📋 **RESTful API** - Well-structured endpoints with clear documentation  
🛡️ **Error Handling** - Comprehensive error handling and validation  
📚 **FastAPI** - Modern, fast Python web framework with automatic API documentation

## Tech Stack

- **Backend**: Python 3.8+
- **Framework**: FastAPI
- **Server**: Uvicorn
- **HTTP Client**: httpx (async)
- **Configuration**: python-dotenv

## Prerequisites

- Python 3.8 or higher
- GitHub Account
- GitHub OAuth App (create one here: https://github.com/settings/developers)

## Setup Instructions

### 1. Create GitHub OAuth Application

1. Go to https://github.com/settings/developers
2. Click "New OAuth App"
3. Fill in the form:
   - **Application name**: GitHub Cloud Connector
   - **Homepage URL**: http://localhost:8000
   - **Authorization callback URL**: http://localhost:8000/auth/callback
4. Copy the **Client ID** and **Client Secret**

### 2. Clone & Install

```bash
# Navigate to project directory
cd github-connector

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your GitHub OAuth credentials
# GITHUB_CLIENT_ID=your_client_id
# GITHUB_CLIENT_SECRET=your_client_secret
```

### 4. Run the Application

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

**Interactive API Documentation**: `http://localhost:8000/docs`

## API Endpoints

### Health & Info

#### `GET /`

Returns API information and available endpoints

```bash
curl http://localhost:8000/
```

#### `GET /health`

Health check endpoint

```bash
curl http://localhost:8000/health
```

### Authentication

#### `GET /auth/login`

Initiates OAuth login flow - redirects to GitHub

```bash
# Visit in browser
http://localhost:8000/auth/login
```

#### `GET /auth/callback?code={code}&state={state}`

OAuth callback endpoint (GitHub redirects here automatically)
Returns access token and user information

**Response Example**:

```json
{
  "message": "Authentication successful",
  "user": {
    "login": "octocat",
    "name": "The Octocat",
    "avatar_url": "https://..."
  },
  "state": "random_state_string"
}
```

### Repositories

#### `GET /repos?username=optional&state={state}`

Fetch repositories for authenticated user or specified username

**Parameters**:

- `username` (optional): GitHub username - if not provided, uses authenticated user
- `state`: Session state from login/callback

**Example**:

```bash
# Get authenticated user's repos
curl "http://localhost:8000/repos?state=your_state"

# Get specific user's repos
curl "http://localhost:8000/repos?username=torvalds&state=your_state"
```

**Response**:

```json
{
  "success": true,
  "count": 5,
  "repositories": [
    {
      "name": "awesome-project",
      "url": "https://github.com/user/awesome-project",
      "description": "A project description",
      "stars": 42,
      "language": "Python",
      "created_at": "2023-01-01T00:00:00Z",
      "updated_at": "2024-04-05T12:30:00Z"
    }
  ]
}
```

### Issues

#### `GET /issues?owner={owner}&repo={repo}&state=open&session_state={state}`

List issues from a repository

**Parameters**:

- `owner`: Repository owner/organization
- `repo`: Repository name
- `state`: Issue state - `open`, `closed`, or `all` (default: `open`)
- `session_state`: Session state from login/callback

**Example**:

```bash
curl "http://localhost:8000/issues?owner=torvalds&repo=linux&state=open&session_state=your_state"
```

**Response**:

```json
{
  "success": true,
  "owner": "torvalds",
  "repo": "linux",
  "state": "open",
  "count": 150,
  "issues": [
    {
      "number": 1234,
      "title": "Fix memory leak in scheduler",
      "state": "open",
      "url": "https://github.com/torvalds/linux/issues/1234",
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-04-03T15:30:00Z",
      "author": "developer_username"
    }
  ]
}
```

#### `POST /create-issue?session_state={state}`

Create a new issue in a repository

**Request Body**:

```json
{
  "owner": "your_username",
  "repo": "your_repo",
  "title": "Bug: Feature X doesn't work",
  "body": "Detailed description of the issue",
  "labels": ["bug", "high-priority"]
}
```

**Example**:

```bash
curl -X POST "http://localhost:8000/create-issue?session_state=your_state" \
  -H "Content-Type: application/json" \
  -d '{
    "owner": "octocat",
    "repo": "Hello-World",
    "title": "Found a bug!",
    "body": "This feature is broken",
    "labels": ["bug"]
  }'
```

**Response**:

```json
{
  "success": true,
  "message": "Issue created successfully",
  "issue": {
    "number": 9999,
    "title": "Found a bug!",
    "url": "https://github.com/octocat/Hello-World/issues/9999",
    "state": "open",
    "created_at": "2024-04-05T14:00:00Z"
  }
}
```

### Commits

#### `GET /commits?owner={owner}&repo={repo}&branch=main&session_state={state}`

Fetch commits from a repository branch

**Parameters**:

- `owner`: Repository owner/organization
- `repo`: Repository name
- `branch`: Branch name (default: `main`)
- `session_state`: Session state from login/callback

**Example**:

```bash
curl "http://localhost:8000/commits?owner=golang&repo=go&branch=master&session_state=your_state"
```

**Response**:

```json
{
  "success": true,
  "owner": "golang",
  "repo": "go",
  "branch": "master",
  "count": 20,
  "commits": [
    {
      "sha": "abc1234",
      "message": "cmd/compile: fix issue with escape analysis",
      "author": "Go Team",
      "date": "2024-04-05T10:30:00Z",
      "url": "https://github.com/golang/go/commit/abc1234"
    }
  ]
}
```

## Complete Workflow Example

### 1. Start the server

```bash
uvicorn main:app --reload
```

### 2. Visit login endpoint (opens GitHub authorization)

```
http://localhost:8000/auth/login
```

### 3. Authorize the app on GitHub

You'll be redirected to the callback endpoint with your session state

### 4. Use the session state for subsequent API calls

```bash
# Example: Get your repositories
curl "http://localhost:8000/repos?state=<your_state>"

# Example: List your repo's open issues
curl "http://localhost:8000/issues?owner=<your_username>&repo=<your_repo>&session_state=<your_state>"

# Example: Create an issue
curl -X POST "http://localhost:8000/create-issue?session_state=<your_state>" \
  -H "Content-Type: application/json" \
  -d '{
    "owner": "<your_username>",
    "repo": "<your_repo>",
    "title": "New feature request",
    "body": "Please implement...",
    "labels": ["enhancement"]
  }'
```

## Code Structure

```
github-connector/
├── main.py                 # FastAPI app and endpoint definitions
├── github_connector.py     # GitHub API client (core business logic)
├── auth.py               # OAuth 2.0 authentication handler
├── config.py             # Configuration management
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variables template
└── README.md            # This file
```

### Key Components

**main.py**

- FastAPI application setup
- REST API endpoint definitions
- Session management for authentication
- Error handling

**github_connector.py**

- `GitHubConnector` class for GitHub API operations
- Methods for repositories, issues, and commits
- Error handling and response formatting

**auth.py**

- `GitHubOAuth` class managing OAuth 2.0 flow
- `get_authorization_url()` - Generate GitHub auth URL
- `get_access_token()` - Exchange code for token
- `get_user_info()` - Retrieve authenticated user data

**config.py**

- `Settings` class for configuration management
- Environment variable loading via python-dotenv
- Configuration validation

## Security Considerations

✅ **Environment Variables** - Secrets stored in .env, not in code  
✅ **State Parameter** - CSRF protection in OAuth flow  
✅ **Token Handling** - Tokens stored in sessions, not exposed in responses  
✅ **HTTPS Ready** - Application can be deployed with HTTPS  
✅ **Error Messages** - Debug info only shown when DEBUG=True

## Error Handling

The API provides clear error responses:

```json
{
  "detail": "Failed to fetch repositories: invalid_credentials"
}
```

Common errors:

- `401` - Not authenticated (no access token)
- `400` - Invalid parameters
- `404` - Repository/user not found
- `500` - Server error

## Deployment Notes

For production deployment:

1. Set `DEBUG=False` in .env
2. Use environment-based secrets management
3. Deploy with HTTPS
4. Use a production ASGI server (e.g., Gunicorn + Uvicorn)
5. Implement database-backed session storage instead of in-memory

## Troubleshooting

**"Invalid state parameter" error**

- Ensure you're using the correct state from /auth/callback
- States expire after application restart (in production, use persistent storage)

**"Access token expired"**

- Re-authenticate via /auth/login to get a fresh token

**"Repository not found"**

- Verify the owner and repo names are correct
- Check if the repository is public or if your token has access

## Implementation Highlights

This connector demonstrates:

✨ **Modern API Design** - RESTful endpoints with clear semantics  
✨ **Async/Await** - Non-blocking I/O with httpx  
✨ **OAuth 2.0** - Professional authentication flow  
✨ **Type Hints** - Full Python type annotations  
✨ **Documentation** - Comprehensive docstrings and endpoint docs  
✨ **Error Handling** - Validation and error recovery  
✨ **Configuration Management** - Secure settings handling  
✨ **Modularity** - Separated concerns (auth, API, config)

## License

Open source - feel free to use and modify as needed.

## Support

For issues or improvements, refer to the GitHub API documentation:

- https://docs.github.com/en/rest

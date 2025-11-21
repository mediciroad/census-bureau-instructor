#!/usr/bin/env python3
"""
Script to create a new GitHub repository using Replit's GitHub connection.
"""

import os
import sys
import requests

def get_access_token():
    """Get GitHub access token from Replit connection."""
    hostname = os.getenv('REPLIT_CONNECTORS_HOSTNAME')
    x_replit_token = None
    
    if os.getenv('REPL_IDENTITY'):
        x_replit_token = f"repl {os.getenv('REPL_IDENTITY')}"
    elif os.getenv('WEB_REPL_RENEWAL'):
        x_replit_token = f"depl {os.getenv('WEB_REPL_RENEWAL')}"
    
    if not x_replit_token:
        raise Exception('REPL_IDENTITY or WEB_REPL_RENEWAL not found')
    
    # Fetch connection settings
    url = f'https://{hostname}/api/v2/connection?include_secrets=true&connector_names=github'
    headers = {
        'Accept': 'application/json',
        'X_REPLIT_TOKEN': x_replit_token
    }
    
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    data = response.json()
    
    connection_settings = data.get('items', [{}])[0]
    access_token = connection_settings.get('settings', {}).get('access_token')
    
    if not access_token:
        raise Exception('GitHub not connected or access token not found')
    
    return access_token

def get_github_user(token):
    """Get the authenticated GitHub user."""
    headers = {
        'Authorization': f'Bearer {token}',
        'Accept': 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28'
    }
    
    response = requests.get('https://api.github.com/user', headers=headers)
    response.raise_for_status()
    return response.json()

def create_repository(token, repo_name, description='', private=False):
    """Create a new GitHub repository."""
    headers = {
        'Authorization': f'Bearer {token}',
        'Accept': 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28'
    }
    
    data = {
        'name': repo_name,
        'description': description,
        'private': private,
        'auto_init': False
    }
    
    response = requests.post('https://api.github.com/user/repos', headers=headers, json=data)
    
    if response.status_code == 201:
        return response.json()
    elif response.status_code == 422:
        raise Exception(f'Repository "{repo_name}" already exists')
    else:
        response.raise_for_status()

def main():
    if len(sys.argv) < 2:
        print("Usage: python create_github_repo.py <repo-name> [description] [--private]")
        print("\nExample:")
        print("  python create_github_repo.py census-viz-tool 'Census Data Visualization Tool'")
        print("  python create_github_repo.py census-viz-tool 'Census Data Visualization Tool' --private")
        sys.exit(1)
    
    repo_name = sys.argv[1]
    description = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else ''
    private = '--private' in sys.argv
    
    try:
        print("🔐 Authenticating with GitHub...")
        token = get_access_token()
        
        print("👤 Getting GitHub user info...")
        user = get_github_user(token)
        username = user['login']
        print(f"✅ Authenticated as: {username}")
        
        print(f"\n📦 Creating repository: {repo_name}")
        print(f"   Description: {description or '(none)'}")
        print(f"   Visibility: {'Private' if private else 'Public'}")
        
        repo = create_repository(token, repo_name, description, private)
        
        print(f"\n✅ Repository created successfully!")
        print(f"   URL: {repo['html_url']}")
        print(f"   Clone URL: {repo['clone_url']}")
        
        print("\n📝 Next steps:")
        print(f"   1. git remote add origin {repo['clone_url']}")
        print(f"   2. git push -u origin main")
        
        return repo['clone_url']
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Script to configure Git authentication for pushing to GitHub from Replit.
"""

import os
import sys
import requests
import subprocess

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

def get_repo_name_from_remote():
    """Extract repository name from git remote."""
    try:
        result = subprocess.run(['git', 'remote', 'get-url', 'origin'], 
                              capture_output=True, text=True, check=True)
        remote_url = result.stdout.strip()
        
        # Extract repo name from URL
        # https://github.com/username/repo.git -> username/repo
        if 'github.com' in remote_url:
            parts = remote_url.rstrip('/').rstrip('.git').split('/')
            return f"{parts[-2]}/{parts[-1]}"
    except subprocess.CalledProcessError:
        return None

def main():
    try:
        print("🔐 Getting GitHub access token from Replit connection...")
        token = get_access_token()
        
        print("👤 Getting GitHub user info...")
        user = get_github_user(token)
        username = user['login']
        print(f"✅ Authenticated as: {username}")
        
        # Try to get repo from existing remote
        repo_path = get_repo_name_from_remote()
        
        if not repo_path:
            print("\n❌ No git remote 'origin' found.")
            print("Please add the remote first:")
            print(f"   git remote add origin https://github.com/{username}/YOUR-REPO-NAME.git")
            sys.exit(1)
        
        print(f"\n📦 Found repository: {repo_path}")
        
        # Create authenticated GIT_URL
        git_url = f"https://{username}:{token}@github.com/{repo_path}.git"
        
        print("\n✅ Git authentication configured!")
        print("\n📝 To push your code, run:")
        print(f"   git push {git_url} main")
        print("\n   Or if you want to set this as default:")
        print(f"   git remote set-url origin {git_url}")
        print(f"   git push -u origin main")
        
        # Also print the GIT_URL for reference
        print("\n💡 You can also save this as a GIT_URL secret and use: git push $GIT_URL")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()

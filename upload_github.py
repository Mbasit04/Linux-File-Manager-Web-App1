#!/usr/bin/env python
"""
Script to push project to GitHub using GitPython with explicit git path
"""
from git import Repo
import os
import sys

def find_git_executable():
    """Find git executable in common locations"""
    common_paths = [
        r"C:\Program Files\Git\cmd\git.exe",
        r"C:\Program Files (x86)\Git\cmd\git.exe",
        r"C:\Program Files\Git\bin\git.exe",
        r"C:\Users\%USERNAME%\AppData\Local\Programs\Git\cmd\git.exe",
    ]
    
    # Expand username
    common_paths = [p.replace("%USERNAME%", os.environ.get("USERNAME", "")) for p in common_paths]
    
    for path in common_paths:
        if os.path.exists(path):
            print(f"✓ Found git at: {path}")
            return path
    
    # Try using system path
    try:
        import subprocess
        result = subprocess.run(['where', 'git'], capture_output=True, text=True)
        if result.returncode == 0:
            path = result.stdout.strip()
            print(f"✓ Found git in PATH at: {path}")
            return path
    except:
        pass
    
    return None

def push_to_github():
    try:
        print("=" * 60)
        print("GITHUB UPLOAD SCRIPT")
        print("=" * 60)
        
        # Find git executable
        git_path = find_git_executable()
        
        if git_path:
            print(f"\nUsing git: {git_path}\n")
            os.environ['GIT_PYTHON_GIT_EXECUTABLE'] = git_path
        else:
            print("WARNING: Could not find git executable!")
            print("Please ensure Git for Windows is installed.\n")
        
        # Get the repository
        repo = Repo('.')
        
        # Check git status
        print("=" * 60)
        print("REPOSITORY STATUS")
        print("=" * 60)
        print(f"Current branch: {repo.active_branch}")
        
        untracked = list(repo.untracked_files)
        if untracked:
            print(f"\nUntracked files ({len(untracked)}):")
            for f in untracked[:15]:
                print(f"  - {f}")
            if len(untracked) > 15:
                print(f"  ... and {len(untracked) - 15} more")
        
        # Add all files
        print("\n" + "=" * 60)
        print("STAGING FILES")
        print("=" * 60)
        print("Adding all files...")
        repo.git.add(A=True)
        print("✓ All files staged successfully")
        
        # Get staged changes
        staged = list(repo.index.diff('HEAD'))
        print(f"\nStaged changes: {len(staged)} items")
        
        # Create commit
        print("\n" + "=" * 60)
        print("CREATING COMMIT")
        print("=" * 60)
        commit = repo.index.commit("Initial commit: Upload project files to GitHub")
        print(f"✓ Commit created: {commit.hexsha[:7]}")
        print(f"  Message: {commit.message.strip()}")
        
        # Check remote
        print("\n" + "=" * 60)
        print("PUSHING TO GITHUB")
        print("=" * 60)
        
        try:
            origin = repo.remote('origin')
            print(f"Remote URL: {origin.url}")
        except:
            print("Adding remote origin...")
            repo.create_remote('origin', 'https://github.com/Mbasit04/Linux-File-Manager-Web-App1.git')
            origin = repo.remote('origin')
            print(f"Remote added: {origin.url}")
        
        print("\nPushing to GitHub...")
        origin.push()
        print("✓ Project pushed to GitHub successfully!")
        
        print("\n" + "=" * 60)
        print("SUCCESS!")
        print("=" * 60)
        print(f"Repository: https://github.com/Mbasit04/Linux-File-Manager-Web-App1")
        print(f"Branch: {repo.active_branch}")
        print(f"Commit: {commit.hexsha[:7]}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = push_to_github()
    sys.exit(0 if success else 1)

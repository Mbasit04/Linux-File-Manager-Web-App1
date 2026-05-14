#!/usr/bin/env python
"""
Script to push project to GitHub
"""
from git import Repo
import os

def push_to_github():
    try:
        # Get the repository
        repo = Repo('.')
        
        # Check git status
        print("=" * 50)
        print("GIT STATUS")
        print("=" * 50)
        print(f"Current branch: {repo.active_branch}")
        
        untracked = list(repo.untracked_files)
        if untracked:
            print(f"\nUntracked files ({len(untracked)}):")
            for f in untracked[:10]:
                print(f"  - {f}")
            if len(untracked) > 10:
                print(f"  ... and {len(untracked) - 10} more")
        
        modified = list(repo.index.diff(None))
        if modified:
            print(f"\nModified files ({len(modified)}):")
            for item in modified[:10]:
                print(f"  - {item.b_path}")
            if len(modified) > 10:
                print(f"  ... and {len(modified) - 10} more")
        
        # Add all files
        print("\n" + "=" * 50)
        print("STAGING FILES")
        print("=" * 50)
        repo.git.add(A=True)
        print("✓ All files staged successfully")
        
        # Create commit
        print("\n" + "=" * 50)
        print("CREATING COMMIT")
        print("=" * 50)
        repo.index.commit("Initial commit: Upload project files to GitHub")
        print("✓ Commit created successfully")
        
        # Push to remote
        print("\n" + "=" * 50)
        print("PUSHING TO GITHUB")
        print("=" * 50)
        origin = repo.remote('origin')
        print(f"Remote URL: {origin.url}")
        origin.push()
        print("✓ Project pushed to GitHub successfully!")
        
        print("\n" + "=" * 50)
        print("SUCCESS!")
        print("=" * 50)
        print(f"Repository: {origin.url}")
        print(f"Branch: {repo.active_branch}")
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == '__main__':
    success = push_to_github()
    exit(0 if success else 1)

# GitHub Upload Instructions

## Issue
Git is not available in your system PATH, but your repository on GitHub is already configured.

## Solution

### Option 1: Install Git (Recommended)
1. Go to https://git-scm.com/download/win
2. Download Git for Windows
3. Run the installer and complete the installation
4. **Restart VS Code** after installation

### Option 2: Use VS Code's Built-in Git Integration
If you restart VS Code, it may detect git installation automatically.

### Option 3: Manual Steps After Git Installation

Once Git is installed, run these commands in VS Code's terminal:

```bash
# Navigate to your project folder
cd c:\Users\User\Desktop\command-executor

# Initialize git (if not already done)
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Upload project files to GitHub"

# Add remote (if not already done)
git remote add origin https://github.com/Mbasit04/Linux-File-Manager-Web-App1.git

# Push to GitHub
git push -u origin master
```

## What's in Your Project:
- app.py - Flask application
- templates/ - HTML files
- static/ - CSS/JS files
- requirements.txt - Python dependencies
- README.md - Project documentation

## Next Steps:
1. **Install Git for Windows** from https://git-scm.com/download/win
2. **Restart VS Code**
3. **Run the commands above in the terminal**
4. Your project will be uploaded to GitHub!

If you encounter any issues after installing Git, let me know!

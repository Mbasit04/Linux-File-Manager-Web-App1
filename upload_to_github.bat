@echo off
REM Batch file to push project to GitHub
REM Run this after installing Git for Windows

echo.
echo ========================================
echo   GitHub Upload Script
echo ========================================
echo.

REM Change to project directory
cd /d "c:\Users\User\Desktop\command-executor"

REM Initialize git repository
echo [1/5] Initializing git repository...
git init
if errorlevel 1 (
    echo ERROR: Git command failed. Please ensure Git is installed and in PATH.
    pause
    exit /b 1
)

REM Configure git user (optional, but recommended)
echo [2/5] Configuring git user...
git config user.name "Your Name"
git config user.email "your.email@example.com"

REM Add all files to staging area
echo [3/5] Staging all files...
git add .
if errorlevel 1 (
    echo ERROR: Failed to add files
    pause
    exit /b 1
)

REM Create initial commit
echo [4/5] Creating commit...
git commit -m "Initial commit: Upload project files to GitHub"
if errorlevel 1 (
    echo ERROR: Failed to create commit
    pause
    exit /b 1
)

REM Add remote repository
echo [5/5] Adding remote repository...
git remote add origin https://github.com/Mbasit04/Linux-File-Manager-Web-App1.git 2>nul

REM Push to GitHub
echo.
echo Pushing to GitHub...
git push -u origin master

if errorlevel 1 (
    echo.
    echo ERROR: Push failed. Please check your GitHub credentials and internet connection.
    pause
    exit /b 1
)

echo.
echo ========================================
echo   SUCCESS! Project uploaded to GitHub!
echo ========================================
echo.
echo Your repository: https://github.com/Mbasit04/Linux-File-Manager-Web-App1
echo.
pause

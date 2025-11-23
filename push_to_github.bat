@echo off
echo ========================================
echo FinCloud - Push to GitHub
echo ========================================
echo.

set /p GITHUB_USERNAME="Enter your GitHub username: "
set /p REPO_NAME="Enter repository name (default: FinCloud): "

if "%REPO_NAME%"=="" set REPO_NAME=FinCloud

echo.
echo Step 1: Adding remote repository...
git remote add origin https://github.com/%GITHUB_USERNAME%/%REPO_NAME%.git 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Remote already exists, updating...
    git remote set-url origin https://github.com/%GITHUB_USERNAME%/%REPO_NAME%.git
)

echo.
echo Step 2: Setting branch to main...
git branch -M main

echo.
echo ========================================
echo IMPORTANT: Create the repository on GitHub first!
echo ========================================
echo.
echo 1. Go to: https://github.com/new
echo 2. Repository name: %REPO_NAME%
echo 3. Description: Bayesian Optimization Powered Portfolio Optimization Platform
echo 4. Choose Public or Private
echo 5. DO NOT initialize with README, .gitignore, or license
echo 6. Click "Create repository"
echo.
pause

echo.
echo Step 3: Pushing to GitHub...
git push -u origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo Success! Your code is on GitHub!
    echo ========================================
    echo Repository: https://github.com/%GITHUB_USERNAME%/%REPO_NAME%
) else (
    echo.
    echo ========================================
    echo Push failed!
    echo ========================================
    echo Make sure you:
    echo 1. Created the repository on GitHub
    echo 2. Have the correct username
    echo 3. Have authentication set up (GitHub token or SSH)
    echo.
    echo For authentication, you may need to:
    echo - Use a Personal Access Token instead of password
    echo - Or set up SSH keys
)

pause


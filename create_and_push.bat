@echo off
echo ========================================
echo FinCloud - Create GitHub Repository and Push
echo ========================================
echo.

echo IMPORTANT: You need to create the repository on GitHub first!
echo.
echo Follow these steps:
echo.
echo 1. Open your browser and go to: https://github.com/new
echo.
echo 2. Repository settings:
echo    - Owner: yashika-afk
echo    - Repository name: FinCloud
echo    - Description: Bayesian Optimization Powered Portfolio Optimization Platform
echo    - Visibility: Choose Public or Private
echo    - DO NOT check "Initialize with README"
echo    - DO NOT add .gitignore or license
echo.
echo 3. Click "Create repository"
echo.
echo 4. Come back here and press any key to continue...
pause

echo.
echo Pushing code to GitHub...
git push -u origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo SUCCESS! Your code is on GitHub!
    echo ========================================
    echo.
    echo Repository URL: https://github.com/yashika-afk/FinCloud
    echo.
) else (
    echo.
    echo ========================================
    echo Push failed!
    echo ========================================
    echo.
    echo Possible reasons:
    echo 1. Repository not created yet - make sure you created it on GitHub
    echo 2. Authentication issue - you may need a Personal Access Token
    echo.
    echo For authentication:
    echo 1. Go to: https://github.com/settings/tokens
    echo 2. Generate new token (classic) with 'repo' scope
    echo 3. Use the token as your password when pushing
    echo.
)

pause


@echo off
REM Publishes this folder as a PUBLIC GitHub repo: Omkar6060/build-your-own-jarvis
REM Safe to re-run: it only commits new changes and pushes.
setlocal
cd /d "%~dp0.."
where git >nul 2>nul || (echo Git is not installed: https://git-scm.com/download/win & pause & exit /b 1)

REM --- refuse to publish secrets
if exist ".env" (
  git check-ignore -q .env || (echo STOP: .env exists and is not ignored. & pause & exit /b 1)
)

if not exist ".git" (
  git init -b main || (pause & exit /b 1)
)
git add -A
git diff --cached --name-only | findstr /i /r "\.env$ \.key$ \.pem$ id_rsa id_ed25519" >nul && (echo STOP: a secret-looking file is staged. & git diff --cached --name-only & pause & exit /b 1)
git commit -m "Build Your Own JARVIS: guide + secure starter kit" >nul 2>nul && echo Committed. || echo Nothing new to commit.

git remote get-url origin >nul 2>nul
if errorlevel 1 (
  where gh >nul 2>nul && (
    gh auth status >nul 2>nul && (
      gh repo create Omkar6060/build-your-own-jarvis --public --description "Build your own JARVIS: one AI brain, many agents, nothing happens without your OK. Guide + secure starter kit." --source . --push && goto :done
    )
  )
  echo.
  echo 1. Open https://github.com/new
  echo 2. Name: build-your-own-jarvis   Public   do NOT add a README/license
  echo 3. Press Create, then come back here and press a key.
  pause
  git remote add origin https://github.com/Omkar6060/build-your-own-jarvis.git
)
git push -u origin main || (echo Push failed. Check you are logged in to GitHub. & pause & exit /b 1)

:done
echo.
echo Done: https://github.com/Omkar6060/build-your-own-jarvis
echo Next: Settings ^> Code security ^> turn on Secret scanning + Push protection.
pause

@echo off
rem Rolimons Auto Ad - automatic updates.
rem Creates a Windows scheduled task that runs "git pull" in this repository every 3 hours.
rem The extension notices the new files and reloads itself. No admin rights are needed.
rem Remove it with:  schtasks /delete /tn RolimonsAutoAdUpdate /f
setlocal
for %%I in ("%~dp0..") do set "REPO=%%~fI"

if not exist "%REPO%\.git" (
  echo This folder was not downloaded with "git clone", so it cannot be updated automatically.
  echo See "Updating" in README.md.
  pause
  exit /b 1
)

set "GIT="
for /f "delims=" %%G in ('where git 2^>nul') do if not defined GIT set "GIT=%%G"
if not defined GIT (
  echo Git is not installed. Get it from https://git-scm.com/download/win and run this file again.
  pause
  exit /b 1
)

schtasks /create /f /sc hourly /mo 3 /tn "RolimonsAutoAdUpdate" /tr "\"%GIT%\" -C \"%REPO%\" pull --ff-only"
if errorlevel 1 (
  echo Could not create the scheduled task.
  pause
  exit /b 1
)

"%GIT%" -C "%REPO%" pull --ff-only
echo.
echo Automatic updates are set up. In chrome://extensions load this folder:
echo %REPO%\extension
pause

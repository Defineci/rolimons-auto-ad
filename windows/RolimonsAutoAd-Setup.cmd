@echo off
rem Rolimons Auto Ad - installer. No admin rights needed.
rem Downloads the extension to your user folder and keeps it up to date.
rem Uninstall: schtasks /delete /tn RolimonsAutoAdUpdate /f  and delete the RolimonsAutoAd folder.
setlocal
set "HOME_DIR=%USERPROFILE%\RolimonsAutoAd"
set "BASE=https://github.com/Defineci/rolimons-auto-ad/releases/latest/download"
echo Installing Rolimons Auto Ad ...
if not exist "%HOME_DIR%" mkdir "%HOME_DIR%"

curl.exe -fsSL -o "%HOME_DIR%\update.cmd" "%BASE%/update.cmd" || goto :fail
curl.exe -fsSL -o "%HOME_DIR%\update.vbs" "%BASE%/update.vbs" || goto :fail
if exist "%HOME_DIR%\version.txt" del "%HOME_DIR%\version.txt"
call "%HOME_DIR%\update.cmd" || goto :fail

schtasks /create /f /sc minute /mo 10 /tn "RolimonsAutoAdUpdate" /tr "wscript.exe //B \"%HOME_DIR%\update.vbs\"" >nul || echo Could not set up automatic updates.

<nul set /p "=%HOME_DIR%\extension" | clip
echo.
echo Installed. One last step in your browser:
echo   1. Open chrome://extensions and turn on "Developer mode".
echo   2. Click "Load unpacked", paste the path (already copied) and confirm:
echo      %HOME_DIR%\extension
explorer "%HOME_DIR%\extension"
echo.
pause
exit /b 0

:fail
echo.
echo Installation failed. Check your internet connection and run this file again.
pause
exit /b 1

@echo off
rem Rolimons Auto Ad - updater, run by the scheduled task "RolimonsAutoAdUpdate".
rem Uses only curl.exe and tar.exe that ship with Windows 10/11.
rem The extension notices the new files and reloads itself.
setlocal
set "HOME_DIR=%~dp0"
set "BASE=https://github.com/Defineci/rolimons-auto-ad/releases/latest/download"
set "TMPD=%TEMP%\rolimons-auto-ad"
if not exist "%TMPD%" mkdir "%TMPD%"

curl.exe -fsSL -o "%TMPD%\version.txt" "%BASE%/version.txt" || exit /b 1
set "NEW="
set /p NEW=<"%TMPD%\version.txt"
set "OLD="
if exist "%HOME_DIR%version.txt" set /p OLD=<"%HOME_DIR%version.txt"
if "%NEW%"=="%OLD%" if exist "%HOME_DIR%extension\manifest.json" exit /b 0

curl.exe -fsSL -o "%TMPD%\extension.zip" "%BASE%/rolimons-auto-ad.zip" || exit /b 1
if not exist "%HOME_DIR%extension" mkdir "%HOME_DIR%extension"
tar.exe -xf "%TMPD%\extension.zip" -C "%HOME_DIR%extension" || exit /b 1
copy /y "%TMPD%\version.txt" "%HOME_DIR%version.txt" >nul
exit /b 0

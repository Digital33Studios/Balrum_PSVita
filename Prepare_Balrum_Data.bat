@echo off
setlocal
if "%~1"=="" (
  set /p "GAME=Enter PC Balrum install folder: "
) else (
  set "GAME=%~1"
)
if "%~2"=="" (
  set "OUT=%~dp0prepared"
) else (
  set "OUT=%~2"
)
python "%~dp0Prepare_Balrum_Data.py" "%GAME%" "%OUT%"
if errorlevel 1 (
  echo Data preparation failed.
  pause
  exit /b 1
)
pause

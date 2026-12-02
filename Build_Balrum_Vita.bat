@echo off
setlocal
set /p "GAME=Enter PC Balrum 1.7 installation folder: "
set /p "OUT=Enter a new output directory (no spaces, e.g. C:\BalrumVita): "
python "%~dp0Build_Balrum_Vita.py" "%GAME%" "%OUT%"
if errorlevel 1 echo Build failed. Review the messages above. Use a new output directory on retry.
pause

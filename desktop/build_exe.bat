@echo off
title Build OpenFlow Desktop Standalone EXE
cd /d "%~dp0"

echo [1/2] Installazione PyInstaller...
python -m pip install pyinstaller

echo.
echo [2/2] Compilazione eseguibile unico OpenFlow.exe...
pyinstaller --noconsole --onefile ^
    --name "OpenFlow" ^
    --add-data "openflow;openflow" ^
    main.py

echo.
echo ========================================================
echo  Build completata! L'eseguibile si trova in dist\OpenFlow.exe
echo ========================================================
pause

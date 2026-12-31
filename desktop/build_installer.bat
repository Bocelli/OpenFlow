@echo off
title Build OpenFlow Desktop Standalone EXE and Installer
cd /d "%~dp0"

echo ========================================================
echo  [1/3] Compilazione eseguibile unico con PyInstaller...
echo ========================================================
pyinstaller --noconsole --onefile ^
    --icon "assets\app.ico" ^
    --name "OpenFlow" ^
    --exclude-module PySide6.QtWebEngineWidgets ^
    --exclude-module PySide6.QtWebEngineCore ^
    --exclude-module PySide6.QtPdf ^
    --exclude-module PySide6.QtPdfWidgets ^
    main.py

echo.
echo ========================================================
echo  [2/3] Verifica compilatore Inno Setup...
echo ========================================================
set ISCC="%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not exist %ISCC% set ISCC="C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if not exist %ISCC% set ISCC="C:\Program Files\Inno Setup 6\ISCC.exe"

if not exist %ISCC% (
    echo [ERRORE] Inno Setup non trovato! Installa Inno Setup per generare l'installer.
    pause
    exit /b 1
)

echo.
echo ========================================================
echo  [3/3] Compilazione installer Windows (Inno Setup)...
echo ========================================================
%ISCC% "installer.iss"

echo.
echo ========================================================
echo  TUTTO COMPLETATO CON SUCCESSO!
echo  Installer: dist\installer\OpenFlow-Setup-v1.1.0.exe
echo ========================================================
pause

@echo off
chcp 65001 >nul
set "PROJECT_DIR=%~dp0"

echo ============================================
echo   CS2 CFG Vault - Build EXE
echo ============================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [Error] Python not found. Please install Python 3.12+
    pause
    exit /b 1
)

echo [1/4] Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [Error] Failed to install dependencies.
    pause
    exit /b 1
)

echo [2/4] Installing PyInstaller...
pip install pyinstaller
if %errorlevel% neq 0 (
    echo [Error] Failed to install PyInstaller.
    pause
    exit /b 1
)

echo [2.5/4] Generating app icon...
pip install Pillow >nul 2>&1
python generate_icon.py
echo.

echo [3/4] Building EXE...
pyinstaller --noconfirm ^
    --windowed ^
    --onefile ^
    --name "CS2_CFG_Vault" ^
    --icon "app_icon.ico" ^
    --add-data "database;database" ^
    --add-data "core;core" ^
    --add-data "ui;ui" ^
    --add-data "resources;resources" ^
    --hidden-import "sqlite3" ^
    --hidden-import "PyQt6" ^
    --hidden-import "PyQt6.QtCore" ^
    --hidden-import "PyQt6.QtGui" ^
    --hidden-import "PyQt6.QtWidgets" ^
    main.py

rem Update shortcut icon too
powershell -Command ^
    $WS = New-Object -ComObject WScript.Shell; ^
    $SC = $WS.CreateShortcut([Environment]::GetFolderPath('Desktop') + '\CS2 CFG Vault.lnk'); ^
    $SC.TargetPath = '%PROJECT_DIR%CS2_CFG_Vault.exe'; ^
    $SC.WorkingDirectory = '%PROJECT_DIR%'; ^
    $SC.Description = 'CS2 Config File Manager'; ^
    $SC.IconLocation = '%PROJECT_DIR%app_icon.ico,0'; ^
    $SC.Save()

if %errorlevel% neq 0 (
    echo [Error] Build failed.
    pause
    exit /b 1
)

echo [4/4] Creating desktop shortcut...
copy /Y "dist\CS2_CFG_Vault.exe" "%PROJECT_DIR%CS2_CFG_Vault.exe" >nul

powershell -Command ^
    $WS = New-Object -ComObject WScript.Shell; ^
    $SC = $WS.CreateShortcut([Environment]::GetFolderPath('Desktop') + '\CS2 CFG Vault.lnk'); ^
    $SC.TargetPath = '%PROJECT_DIR%CS2_CFG_Vault.exe'; ^
    $SC.WorkingDirectory = '%PROJECT_DIR%'; ^
    $SC.Description = 'CS2 Config File Manager'; ^
    $SC.IconLocation = '%PROJECT_DIR%app_icon.ico,0'; ^
    $SC.Save()

echo.
echo ============================================
echo   Build Complete!
echo.
echo   EXE: %PROJECT_DIR%CS2_CFG_Vault.exe
echo   Shortcut: Desktop -^> "CS2 CFG Vault"
echo ============================================
pause

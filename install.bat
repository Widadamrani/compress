@echo off
REM Install script for video compressor dependencies
cd /d "%~dp0"
echo Installing dependencies from: %CD%
pip install -r requirements.txt
if %ERRORLEVEL% EQU 0 (
    echo.
    echo Installation successful!
    echo You can now run: python app.py
) else (
    echo.
    echo Installation failed. Please check the error messages above.
    exit /b 1
)


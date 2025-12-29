@echo off
title Odoo-Cursor Integration Setup
echo.
echo ========================================
echo   Odoo-Cursor Integration Setup
echo ========================================
echo.
echo Starting setup wizard...
echo.

REM Try to find Python
where python >nul 2>&1
if %ERRORLEVEL% == 0 (
    python "%~dp0SETUP.py"
) else (
    where python3 >nul 2>&1
    if %ERRORLEVEL% == 0 (
        python3 "%~dp0SETUP.py"
    ) else (
        echo ERROR: Python not found!
        echo.
        echo Please install Python from https://python.org
        echo Make sure to check "Add Python to PATH" during installation.
        echo.
    )
)

echo.
pause


@echo off
setlocal
title PETRICK Builder

echo ========================================
echo          PETRICK Windows Builder
echo ========================================
echo.

where py >nul 2>nul
if not errorlevel 1 (
    set "PYTHON=py -3"
    goto python_found
)

where python >nul 2>nul
if not errorlevel 1 (
    set "PYTHON=python"
    goto python_found
)

echo ERROR: Python was not found.
echo Install Python 3.10 or newer from https://www.python.org/downloads/windows/
echo Enable "Add Python to PATH" during installation.
echo.
pause
exit /b 1

:python_found
echo Python launcher found.
echo.
echo NOTE: Downloads may take a few minutes depending on your internet connection.
echo Pip will wait up to 120 seconds per connection and retry up to 10 times.
echo.

%PYTHON% -m pip install --upgrade pip --default-timeout=120 --retries 10 --disable-pip-version-check
if errorlevel 1 goto failed

echo.
echo Installing PETRICK interface...
%PYTHON% -m pip install -r requirements.txt --default-timeout=120 --retries 10
if errorlevel 1 goto failed

echo.
echo Installing EXE builder...
%PYTHON% -m pip install pyinstaller --default-timeout=120 --retries 10
if errorlevel 1 goto failed

echo.
echo Building PETRICK.exe...
%PYTHON% -m PyInstaller --noconfirm --clean --windowed --name PETRICK --collect-all customtkinter app.py
if errorlevel 1 goto failed

echo.
echo ========================================
echo BUILD COMPLETE!
echo App folder: dist\PETRICK\
echo Start: dist\PETRICK\PETRICK.exe
echo ========================================
pause
exit /b 0

:failed
echo.
echo BUILD FAILED.
echo This may be a network, Python, or package installation issue.
echo Take a screenshot of the LAST 15-20 lines and send it to ChatGPT.
echo.
pause
exit /b 1

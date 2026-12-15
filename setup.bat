@echo off
setlocal enabledelayedexpansion

echo ===================================================
echo Launching Playwright Automation Suite Setup...
echo ===================================================

:: 1. Verify Git Installation & Auto-Install if missing
git --version >nul 2>&1
if %errorlevel% neq 0 (
    set "DEVICE=%HOSTNAME%"
    echo 1. Git is not installed on this system!
    echo 1. Please contact IT to add Git to your 'Software Center' on this device/laptop # !DEVICE!
)
set "DEVICE=%COMPUTERNAME%"
echo 1. Git is installed on your device %DEVICE%

:: 2. Auto-configure Git Environment for GC TFS / ALM
echo 2a. Configuring Git to connect to Azure DevOps...
git config --global http.https://ca.allowntlmauth true
git config --global credential.helper manager

:: Dynamically parse %USERNAME% (Expected format: FirstName.LastName)
set "RAW_USER=%USERNAME%"
echo !RAW_USER! | findstr /C:"." >nul
if %errorlevel% equ 0 (
    for /f "tokens=1,2 delims=." %%a in ("!RAW_USER!") do (
        set "FIRST_NAME=%%a"
        set "LAST_NAME=%%b"
    )
    git config --global user.name "!FIRST_NAME! !LAST_NAME!"
    git config --global user.email "!RAW_USER!@cic.gc.ca"
    echo 2b. Git Name and Email applied as: !FIRST_NAME! !LAST_NAME! ^(!RAW_USER!@cic.gc.ca^)
) else (
    git config --global user.name "!RAW_USER!"
    git config --global user.email "!RAW_USER!@cic.gc.ca"
    echo 2b. Git Name and Email applied as fallback: !RAW_USER!
)

:: 3. Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 3. Error: Python is not installed or not added to your PATH environment variables.
    pause
    exit /b
)
for /f "tokens=*" %%i in ('python --version 2^>^&1') do set "python_version=%%i"
echo 3. Python is installed: %python_version%

:: 4. Set up virtual environment & handle previous failures
if exist .venv (
    if not exist .venv\.setup_success (
        echo 4. Previous setup attempt failed. Deleting corrupted '.venv' folder...
        rmdir /s /q .venv
    )
)

if not exist .venv (
    echo 4. Virtual environment not found. Creating a new one...
    python -m venv .venv
)
echo 4. Virtual environment is ready under '.venv' directory

:: 5. Activate environment and install dependencies from pyproject.toml
echo 5a. installing python modules and dependencies...
call .venv\Scripts\activate
python -m pip install --upgrade pip --quiet
if %errorlevel% neq 0 goto ERROR_HANDLER

pip install -e . --quiet
if %errorlevel% neq 0 goto ERROR_HANDLER

:: 5b. Verify Playwright browsers are installed
echo 5b. Installing playwright browsers...
playwright install
if %errorlevel% neq 0 goto ERROR_HANDLER

:: 6. Launch the Credential Manager GUI to populate *.env files
echo 6. Launching Credential Manager GUI...
echo    Please enter your credentials and click 'Save & Encrypt to .env', then close the window.
python env\a_password_encryptor_upgrade.py
if %errorlevel% neq 0 goto ERROR_HANDLER

:: Create tracking file marking this setup as completely successful
echo success > .venv\.setup_success

:: 7. Keep terminal open inside the activated .venv
echo ===================================================
echo Setup and credential configuration complete!
echo Your virtual environment (.venv) is active below.
echo Run your tests now (e.g., pytest) or type 'deactivate' to exit.
echo ===================================================

cmd /k

:ERROR_HANDLER
echo ===================================================
echo CRITICAL ERROR: The setup script failed during installation steps.
echo The environment will be completely wiped on the next run.
echo ===================================================
pause
exit /b
#!/usr/bin/env bash

# Function to handle critical errors
error_handler() {
    echo "==================================================="
    echo "CRITICAL ERROR: The setup script failed during installation steps."
    echo "The environment will be completely wiped on the next run."
    echo "==================================================="
    read -n 1 -s -r -p "Press any key to exit..."
    echo ""
    exit 1
}

echo "==================================================="
echo "Launching Playwright Automation Suite Setup..."
echo "==================================================="

# 1. Verify Git Installation
DEVICE=$(hostname)
if ! command -v git &> /dev/null; then
    echo "1. Git is not installed on this system!"
    echo "1. Please install Git (e.g., via Xcode Command Line Tools, Homebrew, or apt) or contact IT for device # $DEVICE"
    exit 1
fi
echo "1. Git is installed on your device $DEVICE"

# 2. Auto-configure Git Environment for GC TFS / ALM
echo "2a. Configuring Git to connect to Azure DevOps..."
git config --global http.https://ca.allowntlmauth true

# Set OS-appropriate credential helper
if [[ "$OSTYPE" == "darwin"* ]]; then
    git config --global credential.helper osxkeychain
else
    git config --global credential.helper store
fi

# Dynamically parse $USER (Expected format: FirstName.LastName)
RAW_USER="${USER:-$(whoami)}"
if [[ "$RAW_USER" == *.* ]]; then
    FIRST_NAME="${RAW_USER%%.*}"
    LAST_NAME="${RAW_USER#*.}"
    git config --global user.name "$FIRST_NAME $LAST_NAME"
    git config --global user.email "${RAW_USER}@cic.gc.ca"
    echo "2b. Git Name and Email applied as: $FIRST_NAME $LAST_NAME (${RAW_USER}@cic.gc.ca)"
else
    git config --global user.name "$RAW_USER"
    git config --global user.email "${RAW_USER}@cic.gc.ca"
    echo "2b. Git Name and Email applied as fallback: $RAW_USER"
fi

# 3. Check if Python is installed (macOS/Linux typically use python3)
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "3. Error: Python is not installed or not added to your PATH environment variables."
    read -n 1 -s -r -p "Press any key to exit..."
    echo ""
    exit 1
fi

python_version=$($PYTHON_CMD --version 2>&1)
echo "3. Python is installed: $python_version"

# 4. Set up virtual environment & handle previous failures
if [ -d ".venv" ]; then
    if [ ! -f ".venv/.setup_success" ]; then
        echo "4. Previous setup attempt failed. Deleting corrupted '.venv' folder..."
        rm -rf .venv
    fi
fi

if [ ! -d ".venv" ]; then
    echo "4. Virtual environment not found. Creating a new one..."
    $PYTHON_CMD -m venv .venv || error_handler
fi
echo "4. Virtual environment is ready under '.venv' directory"

# 5. Activate environment and install dependencies from pyproject.toml
echo "5a. Installing python modules and dependencies..."
source .venv/bin/activate || error_handler

python -m pip install --upgrade pip --quiet || error_handler
pip install -e . --quiet || error_handler

# 5b. Verify Playwright browsers are installed
echo "5b. Installing playwright browsers..."
playwright install || error_handler

# 6. Launch the Credential Manager GUI to populate *.env files
echo "6. Launching Credential Manager GUI..."
echo "   Please enter your credentials and click 'Save & Encrypt to .env', then close the window."
python env/a_password_encryptor_upgrade.py || error_handler

# Create tracking file marking this setup as completely successful
echo "success" > .venv/.setup_success

# 7. Keep terminal open inside the activated .venv
echo "==================================================="
echo "Setup and credential configuration complete!"
echo "Your virtual environment (.venv) is active below."
echo "Run your tests now (e.g., pytest) or type 'deactivate' to exit."
echo "==================================================="

# Start an interactive subshell with the virtual environment active
exec "$SHELL"

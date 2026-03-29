#!/bin/bash

# ================================================
#  YouTube Data Weaver - Mac One-Click Launcher
#  Mirrors the Windows start.bat functionality
# ================================================

# IMPORTANT: Make this script executable on first run
# The script will handle this automatically

SCRIPT_PATH="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_PATH"

# Make sure this script is executable
chmod +x "$SCRIPT_PATH/start.command" 2>/dev/null

clear
echo "================================================"
echo "  YouTube Data Weaver Portable - Mac"
echo "  Starting..."
echo "================================================"
echo ""

# Directories
PYTHON_DIR="$SCRIPT_PATH/python_mac"
BACKEND_DIR="$SCRIPT_PATH/backend"
VENV_DIR="$PYTHON_DIR/venv"

# ================================================
# STEP 1: Check/Install Python
# ================================================

setup_python() {
    echo "[1/4] Checking Python installation..."
    
    # Check if we already have a working venv
    if [ -f "$VENV_DIR/bin/python3" ]; then
        echo "  ✓ Portable Python environment found."
        PYTHON_EXE="$VENV_DIR/bin/python3"
        PIP_EXE="$VENV_DIR/bin/pip"
        return 0
    fi
    
    # Check for system python3
    if command -v python3 &> /dev/null; then
        SYSTEM_PYTHON="python3"
        echo "  ✓ Found system Python: $(python3 --version)"
    else
        echo "  ✗ Python 3 not found. Installing..."
        echo ""
        
        # Check for Homebrew
        if ! command -v brew &> /dev/null; then
            echo "  Installing Homebrew (standard Mac package manager)..."
            echo "  This is safe and commonly used on Mac."
            echo ""
            /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
            
            # Add Homebrew to PATH
            if [ -f "/opt/homebrew/bin/brew" ]; then
                eval "$(/opt/homebrew/bin/brew shellenv)"
                export PATH="/opt/homebrew/bin:$PATH"
            elif [ -f "/usr/local/bin/brew" ]; then
                eval "$(/usr/local/bin/brew shellenv)"
                export PATH="/usr/local/bin:$PATH"
            fi
        fi
        
        # Install Python via Homebrew
        echo "  Installing Python 3..."
        brew install python3
        
        if ! command -v python3 &> /dev/null; then
            echo ""
            echo "  ❌ ERROR: Failed to install Python."
            echo "  Please install Python manually from https://www.python.org/downloads/"
            echo ""
            read -p "Press Enter to exit..."
            exit 1
        fi
        
        SYSTEM_PYTHON="python3"
        echo "  ✓ Python installed successfully"
    fi
    
    # Create portable venv directory
    echo ""
    echo "[2/4] Setting up portable Python environment..."
    mkdir -p "$PYTHON_DIR"
    
    # Create virtual environment
    $SYSTEM_PYTHON -m venv "$VENV_DIR"
    
    if [ ! -f "$VENV_DIR/bin/python3" ]; then
        echo "  ❌ ERROR: Failed to create virtual environment."
        read -p "Press Enter to exit..."
        exit 1
    fi
    
    PYTHON_EXE="$VENV_DIR/bin/python3"
    PIP_EXE="$VENV_DIR/bin/pip"
    echo "  ✓ Portable environment created"
}

# ================================================
# STEP 2: Install Dependencies
# ================================================

install_dependencies() {
    echo ""
    echo "[3/4] Checking dependencies..."
    
    # Activate venv and install requirements
    source "$VENV_DIR/bin/activate"
    
    # Upgrade pip silently
    "$PIP_EXE" install --upgrade pip -q 2>/dev/null
    
    # Install requirements
    "$PIP_EXE" install -r "$BACKEND_DIR/requirements.txt" -q
    
    if [ $? -eq 0 ]; then
        echo "  ✓ All dependencies installed"
    else
        echo "  ⚠ Some dependencies may have failed. Trying to continue..."
    fi
}

# ================================================
# STEP 3: Start Application
# ================================================

start_application() {
    echo ""
    echo "[4/4] Starting application..."
    echo ""
    echo "================================================"
    echo "  🌐 URL: http://localhost:8080"
    echo "  📺 Browser will open automatically"
    echo "  ⛔ Press Ctrl+C to stop the server"
    echo "================================================"
    echo ""
    
    # Set environment
    export PYTHONPATH="$BACKEND_DIR"
    
    # Open browser after delay (in background)
    (sleep 2 && open "http://localhost:8080") &
    
    # Start server
    cd "$BACKEND_DIR"
    "$PYTHON_EXE" -m uvicorn app.main:app --host 0.0.0.0 --port 8080
}

# ================================================
# MAIN EXECUTION
# ================================================

setup_python
install_dependencies
start_application

# Keep window open on error
echo ""
echo "Server stopped."
read -p "Press Enter to close this window..."

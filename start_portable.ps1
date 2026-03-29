$ErrorActionPreference = "Stop"

$pythonVersion = "3.11.9"
$pythonUrl = "https://www.python.org/ftp/python/$pythonVersion/python-$pythonVersion-embed-amd64.zip"
$pythonDir = Join-Path $PSScriptRoot "python_embed"
$pythonExe = Join-Path $pythonDir "python.exe"
$backendDir = Join-Path $PSScriptRoot "backend"

# 1. Setup Python
if (-not (Test-Path $pythonExe)) {
    Write-Host "Setting up portable Python environment..."
    
    # Clean up potentially broken install
    if (Test-Path $pythonDir) {
        Write-Host "Found incomplete installation. Cleaning up..."
        Remove-Item -Recurse -Force $pythonDir
    }
    
    $zipPath = Join-Path $PSScriptRoot "python.zip"
    Write-Host "Downloading Python $pythonVersion..."
    try {
        Invoke-WebRequest -Uri $pythonUrl -OutFile $zipPath
    } catch {
        Write-Error "Failed to download Python. Please check your internet connection."
        Exit 1
    }
    
    Write-Host "Extracting Python..."
    Expand-Archive -Path $zipPath -DestinationPath $pythonDir -Force
    Remove-Item $zipPath
    
    # Enable site-packages (crucial for pip) to allow importing installed modules
    Write-Host "Configuring Python path..."
    $pthFile = Get-ChildItem $pythonDir -Filter "*._pth" | Select-Object -First 1
    if ($pthFile) {
        $content = Get-Content $pthFile.FullName
        $content = $content -replace "#import site", "import site"
        $content | Set-Content $pthFile.FullName
    }
    
    # Install Pip
    Write-Host "Downloading and installing pip..."
    $getPipUrl = "https://bootstrap.pypa.io/get-pip.py"
    $getPipPath = Join-Path $pythonDir "get-pip.py"
    try {
        Invoke-WebRequest -Uri $getPipUrl -OutFile $getPipPath
        & $pythonExe $getPipPath
    } catch {
        Write-Error "Failed to install pip."
        Exit 1
    }
    
    
    # Dependencies will be installed in the next step (global check)
    
    Write-Host "Setup complete!"
} else {
    Write-Host "Portable Python environment found. Starting..."
}

# Always ensure dependencies are installed (in case of updates)
# This is fast if already satisfied.
Write-Host "Checking dependencies..."
try {
    & $pythonExe -m pip install -r (Join-Path $backendDir "requirements.txt") | Out-Null
} catch {
    Write-Host "Warning: Failed to check/install dependencies. Proceeding anyway..."
}

# 2. Start Application
Write-Host "Starting Application..."
Write-Host "The application will be available at http://localhost:8080"
Write-Host "Press Ctrl+C to stop."

# Open browser
Start-Process "http://localhost:8080"

# Set PYTHONPATH so app module can be found
$env:PYTHONPATH = $backendDir

# Run uvicorn via python -m
# We typically need to be in the "backend" directory or have it in path
Push-Location $backendDir
try {
    & $pythonExe -m uvicorn app.main:app --host 0.0.0.0 --port 8080
} finally {
    Pop-Location
}

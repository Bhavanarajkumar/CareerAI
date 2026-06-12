# CareerAI dependency installer with retries (for slow/unstable networks)
# Usage: .\install.ps1

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path "venv\Scripts\python.exe")) {
    Write-Host "Creating virtual environment..."
    python -m venv venv
}

$pip = "venv\Scripts\pip.exe"
$python = "venv\Scripts\python.exe"

Write-Host "Upgrading pip..."
& $python -m pip install --upgrade pip --retries 5 --timeout 300

function Install-Package {
    param([string]$Package)
    $maxAttempts = 3
    for ($i = 1; $i -le $maxAttempts; $i++) {
        Write-Host "`n[$i/$maxAttempts] Installing: $Package"
        & $pip install $Package --retries 5 --timeout 300 --no-cache-dir
        if ($LASTEXITCODE -eq 0) { return $true }
        Write-Host "Retrying in 5 seconds..."
        Start-Sleep -Seconds 5
    }
    return $false
}

# Install in small batches (large wheels downloaded one at a time)
$batches = @(
    "streamlit>=1.32.0",
    "pandas>=2.2.0",
    "plotly>=5.22.0",
    "pdfplumber>=0.11.0",
    "requests>=2.31.0",
    "python-dotenv>=1.0.0",
    "bcrypt>=4.1.0",
    "langchain-core>=0.3.0",
    "openai>=1.40.0",
    "langchain-openai>=0.2.0",
    "langchain-google-genai>=2.0.0"
)

$failed = @()
foreach ($batch in $batches) {
    if (-not (Install-Package $batch)) {
        $failed += $batch
    }
}

if ($failed.Count -gt 0) {
    Write-Host "`nWARNING: Some packages failed to install:"
    $failed | ForEach-Object { Write-Host "  - $_" }
    Write-Host "`nRe-run: .\install.ps1"
    Write-Host "Or install failed packages manually with:"
    Write-Host "  venv\Scripts\pip install <package> --retries 5 --timeout 300 --no-cache-dir"
    exit 1
}

Write-Host "`nAll packages installed successfully!"
Write-Host "Run the app with: venv\Scripts\streamlit run app.py"

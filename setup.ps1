$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectRoot

Write-Host "Setting up TTJ Study in $projectRoot"

$python = $null
foreach ($candidate in @("py", "python", "python3")) {
    if (Get-Command $candidate -ErrorAction SilentlyContinue) {
        $python = $candidate
        break
    }
}

if (-not $python) {
    throw "Python was not found. Install Python 3.10 or newer and enable the Python launcher."
}

if ($python -eq "py") {
    & py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)"
} else {
    & $python -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)"
}
if ($LASTEXITCODE -ne 0) {
    throw "Python 3.10 or newer is required."
}

if (-not (Test-Path ".venv")) {
    if ($python -eq "py") {
        & py -3 -m venv .venv
    } else {
        & $python -m venv .venv
    }
    if ($LASTEXITCODE -ne 0) {
        throw "Could not create the .venv virtual environment."
    }
}

$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    throw "The virtual environment Python executable was not created."
}

& $venvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) {
    throw "Could not update pip."
}

& $venvPython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    throw "Could not install the project dependencies."
}

& $venvPython -m py_compile main.py ttj_quiz.py
if ($LASTEXITCODE -ne 0) {
    throw "The Python source files did not compile."
}

if (-not (Test-Path "ttj_study-pwa\modules.json")) {
    throw "Missing ttj_study-pwa\modules.json."
}
if (-not (Test-Path "ttj_study-pwa\modules")) {
    throw "Missing ttj_study-pwa\modules."
}

Write-Host ""
Write-Host "Setup complete."
Write-Host "Activate the environment:"
Write-Host "  .\.venv\Scripts\Activate.ps1"
Write-Host "Run the desktop app:"
Write-Host "  py main.py"

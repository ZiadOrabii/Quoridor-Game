$ErrorActionPreference = 'Stop'

$exeFolder = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $exeFolder
Set-Location -LiteralPath $projectRoot

$pythonLauncher = Get-Command py -ErrorAction SilentlyContinue
if (-not $pythonLauncher) {
    throw 'Install Python 3.10 or newer for Windows, then run this script again.'
}

$venvPython = Join-Path $exeFolder '.build-venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $venvPython)) {
    & py -3 -m venv (Join-Path $exeFolder '.build-venv')
    if ($LASTEXITCODE -ne 0) { throw 'Could not create the virtual environment.' }
}

& $venvPython -m pip install -r (Join-Path $exeFolder 'requirements.txt') pyinstaller
if ($LASTEXITCODE -ne 0) {
    throw 'Dependency installation failed in .build-venv. If this folder was created by a failed run, delete .build-venv and run the script again.'
}

& $venvPython -m PyInstaller --noconfirm --clean --onefile --windowed `
    --name Quoridor `
    --distpath $exeFolder `
    --workpath (Join-Path $exeFolder 'build') `
    --specpath $exeFolder `
    --paths (Join-Path $projectRoot 'src') `
    --collect-all pygame `
    (Join-Path $projectRoot 'src\main.py')
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed to build the executable.' }

Write-Host "Executable created: $(Join-Path $exeFolder 'Quoridor.exe')"

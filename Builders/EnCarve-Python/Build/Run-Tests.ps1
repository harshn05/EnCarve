[CmdletBinding()]
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]] $PythonArgs
)

$ErrorActionPreference = 'Stop'
$BuildDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = (Resolve-Path (Join-Path $BuildDir '..\..\..')).Path
$Python = Join-Path $RepoRoot 'Builders\EnCarve-Base\Build\runtime\python.exe'

if (-not (Test-Path -LiteralPath $Python -PathType Leaf)) {
    throw "Shared embedded CPython is missing: $Python. Build EnCarve-Base first."
}

$env:PYTHONPATH = $BuildDir
& $Python -m unittest discover -s (Join-Path $BuildDir 'tests') -p 'test_*.py' -v @PythonArgs
exit $LASTEXITCODE

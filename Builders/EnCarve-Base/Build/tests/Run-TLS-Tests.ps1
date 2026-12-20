$ErrorActionPreference = 'Stop'

$testDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$buildDir = Split-Path -Parent $testDir
$python = Join-Path $buildDir 'runtime\python.exe'

if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    Write-Host '[EnCarve] Embedded CPython runtime is missing; bootstrapping it first.'
    $bootstrap = Join-Path $buildDir 'bootstrap.cmd'
    & $env:ComSpec /d /c "`"$bootstrap`""
    if ($LASTEXITCODE -ne 0) {
        throw "CPython bootstrap failed with exit code $LASTEXITCODE."
    }
}

Push-Location $buildDir
try {
    & $python -m unittest discover -s tests -p 'test_tls.py' -v
    if ($LASTEXITCODE -ne 0) {
        throw "TLS regression tests failed with exit code $LASTEXITCODE."
    }
}
finally {
    Pop-Location
}

'EnCarve Base Builder TLS tests passed.'

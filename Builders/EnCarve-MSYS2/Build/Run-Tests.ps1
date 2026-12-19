$ErrorActionPreference = "Stop"
$buildRoot = $PSScriptRoot
Push-Location $buildRoot
try {
    python -m unittest discover -s tests -p "test_*.py" -v
    if ($LASTEXITCODE -ne 0) {
        throw "EnCarve-MSYS2 builder tests failed."
    }
}
finally {
    Pop-Location
}

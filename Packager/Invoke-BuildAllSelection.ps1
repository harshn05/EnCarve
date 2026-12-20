[CmdletBinding()]
param(
    [switch]$Starter,
    [switch]$Deploy,
    [switch]$Package
)

$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path -Parent $PSScriptRoot
$StagingRoot = Join-Path $RepoRoot 'Build-Output\Staging'
$WorkRoot = Join-Path $RepoRoot 'Build-Output\Work'
$BasePython = Join-Path $RepoRoot 'Builders\EnCarve-Base\Build\runtime\python.exe'
$Bootstrap = Join-Path $PSScriptRoot 'bootstrap.py'
$DeployScript = Join-Path $RepoRoot 'Deploy.PS1'
$DeployCommand = Join-Path $RepoRoot 'Deploy.cmd'

if (-not $Starter) { throw 'This helper is intended for an explicitly selected Starter Pack.' }
if (-not (Test-Path -LiteralPath $StagingRoot -PathType Container)) { throw "Staging directory not found: $StagingRoot" }
if ($Deploy -and -not (Test-Path -LiteralPath $DeployScript -PathType Leaf)) { throw "Deploy script not found: $DeployScript" }
if ($Deploy -and -not (Test-Path -LiteralPath $DeployCommand -PathType Leaf)) { throw "Deploy command not found: $DeployCommand" }
if ($Package) {
    if (-not (Test-Path -LiteralPath $BasePython -PathType Leaf)) { throw "Shared CPython runtime not found: $BasePython" }
    if (-not (Test-Path -LiteralPath $Bootstrap -PathType Leaf)) { throw "Packager bootstrap not found: $Bootstrap" }
}

$included = @('EnCarve-Base', 'EnCarve-MSYS2', 'EnCarve-Python')
$excluded = @('EnCarve-ToolChains', 'EnCarve-DotNet')
foreach ($name in $included) {
    $latest = Get-ChildItem -LiteralPath $StagingRoot -Directory -Filter "$name-*" |
        Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName $name) -PathType Container } |
        Sort-Object Name -Descending | Select-Object -First 1
    if (-not $latest) { throw "Starter Pack requires a completed staged payload for $name." }
}

# Deploy.PS1 and the existing packager intentionally discover all staged modules.
# Temporarily hide only the two modules excluded from the Starter Pack, then
# restore them in finally. No staged payload is deleted or modified.
New-Item -ItemType Directory -Force -Path $WorkRoot | Out-Null
$selectionRoot = Join-Path $WorkRoot ('.starter-selection-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $selectionRoot | Out-Null
$moved = [System.Collections.Generic.List[object]]::new()
$failure = $null

try {
    foreach ($name in $excluded) {
        $directories = @(Get-ChildItem -LiteralPath $StagingRoot -Directory -Filter "$name-*")
        foreach ($directory in $directories) {
            $destination = Join-Path $selectionRoot $directory.Name
            Move-Item -LiteralPath $directory.FullName -Destination $destination
            $moved.Add([pscustomobject]@{ Original = $directory.FullName; Hidden = $destination })
        }
    }

    if ($Deploy) {
        Write-Host 'Deploying the recommended Starter Pack: Base + MSYS2 + Python.' -ForegroundColor Cyan
        & (Join-Path $RepoRoot 'Deploy.cmd')
        if ($LASTEXITCODE -ne 0) { throw "Deploy.cmd failed with exit code $LASTEXITCODE." }
    }

    if ($Package) {
        Write-Host 'Packaging only Starter Pack modules: Base + MSYS2 + Python.' -ForegroundColor Cyan
        & $BasePython $Bootstrap
        if ($LASTEXITCODE -ne 0) { throw "Packager bootstrap failed with exit code $LASTEXITCODE." }
    }
}
catch {
    $failure = $_
}
finally {
    $restoreErrors = [System.Collections.Generic.List[string]]::new()
    # Restore in reverse move order so nested or dependent staging operations
    # unwind safely. Select-Object has no -Reverse parameter in Windows PowerShell.
    $restoreItems = @($moved.ToArray())
    [array]::Reverse($restoreItems)
    foreach ($item in $restoreItems) {
        try {
            if (Test-Path -LiteralPath $item.Original) {
                throw "Cannot restore $($item.Hidden): destination already exists at $($item.Original)."
            }
            Move-Item -LiteralPath $item.Hidden -Destination $item.Original
        }
        catch { $restoreErrors.Add($_.Exception.Message) }
    }
    if ($restoreErrors.Count -eq 0) {
        Remove-Item -LiteralPath $selectionRoot -Force -Recurse -ErrorAction SilentlyContinue
    }
    else {
        Write-Error ('Starter selection restoration failed. Hidden staging data remains at ' + $selectionRoot + ': ' + ($restoreErrors -join '; '))
    }
}

if ($failure) { throw $failure }
if ($restoreErrors.Count -gt 0) { throw 'One or more excluded module staging directories could not be restored.' }
Write-Host 'Starter Pack selection completed; excluded module staging directories were restored.' -ForegroundColor Green


$ErrorActionPreference = 'Stop'

$testDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$buildDir = Split-Path -Parent $testDir
$repoRoot = (Resolve-Path (Join-Path $buildDir '..\..\..')).Path

$bootstrap = Get-Content (Join-Path $buildDir 'bootstrap.cmd') -Raw

$checks = @(
    @{ Name = 'Pinned CPython version'; Pass = $bootstrap.Contains('PYTHON_VERSION=3.14.11') },
    @{ Name = 'Official archive SHA-256'; Pass = $bootstrap.Contains('52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964') },
    @{ Name = 'Download cache outside runtime'; Pass = $bootstrap.Contains('Downloads\CPython') },
    @{ Name = 'Windows tar pinned explicitly'; Pass = $bootstrap.Contains('%SystemRoot%\System32\tar.exe') -and -not ($bootstrap -match '(?im)^\s*tar\.exe\s+-xf') },
    @{ Name = 'Temporary extraction'; Pass = $bootstrap.Contains('runtime.bootstrap.tmp') },
    @{ Name = 'Rollback directory'; Pass = $bootstrap.Contains('runtime.bootstrap.backup') },
    @{ Name = 'Native extension smoke test'; Pass = $bootstrap.Contains('import sys,ssl,sqlite3,ctypes') },
    @{ Name = 'Runtime ignored by Git'; Pass = (Get-Content (Join-Path $repoRoot '.gitignore') -Raw).Contains('/Builders/EnCarve-Base/Build/runtime/') }
)

# Four builders require the shared Base interpreter before launching Python code.
foreach ($name in @('Base','MSYS2','ToolChains','DotNet')) {
    $path = Join-Path $repoRoot "Builders\EnCarve-$name\Build\Build.cmd"
    $content = Get-Content $path -Raw

    $checks += @{
        Name = "$name builder bootstraps shared CPython"
        Pass = $content.Contains('bootstrap.cmd')
    }

    $checks += @{
        Name = "$name builder has no system-Python fallback"
        Pass = -not ($content -match '(?im)^\s*(py\.exe|python\.exe)\s+')
    }
}

# EnCarve-Python also uses the shared Base CPython runtime.
# It bootstraps the runtime when missing and does not use system-Python fallbacks.
$pythonLauncher = Get-Content (Join-Path $repoRoot 'Builders\EnCarve-Python\Build\Build.cmd') -Raw
$pythonCli = Get-Content (Join-Path $repoRoot 'Builders\EnCarve-Python\Build\encarve_python\cli.py') -Raw
$pythonMsys2 = Get-Content (Join-Path $repoRoot 'Builders\EnCarve-Python\Build\encarve_python\msys2.py') -Raw

$checks += @{
    Name = 'Python builder uses shared CPython runtime'
    Pass = $pythonLauncher.Contains('set "PYTHON=%BASE_BUILD%\runtime\python.exe"')
}

$checks += @{
    Name = 'Python builder bootstraps shared CPython when missing'
    Pass = $pythonLauncher.Contains('call "%BASE_BUILD%\bootstrap.cmd"')
}

$checks += @{
    Name = 'Python builder has no Python launcher fallback'
    Pass = -not ($pythonLauncher -match '(?im)^\s*py\.exe\s+')
}

$checks += @{
    Name = 'Python builder has no system-Python PATH fallback'
    Pass = -not ($pythonLauncher -match '(?im)^\s*python\.exe\s+')
}

$checks += @{
    Name = 'WinPython target version comes from MSYS2 package discovery'
    Pass = $pythonCli.Contains('discover_python_package(') -and $pythonCli.Contains('msys2_package.python_version')
}

$checks += @{
    Name = 'MSYS2 Python package discovery reads official package page'
    Pass = $pythonMsys2.Contains('discover_python_package') -and $pythonMsys2.Contains('package_url')
}

$failed = @($checks | Where-Object { -not $_.Pass })

$checks | ForEach-Object {
    '{0}: {1}' -f $(if ($_.Pass) { 'PASS' } else { 'FAIL' }), $_.Name
}

if ($failed.Count) {
    throw "$($failed.Count) shared CPython contract check(s) failed."
}

'EnCarve shared CPython contract tests passed.'

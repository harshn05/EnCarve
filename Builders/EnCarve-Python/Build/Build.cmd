
@echo off
setlocal EnableExtensions

set "BUILD_DIR=%~dp0"
set "REPO_ROOT=%BUILD_DIR%..\..\.."
for %%I in ("%REPO_ROOT%") do set "REPO_ROOT=%%~fI"

set "BASE_BUILD=%REPO_ROOT%\Builders\EnCarve-Base\Build"
set "PYTHON=%BASE_BUILD%\runtime\python.exe"

if not exist "%PYTHON%" (
    echo [EnCarve] Shared embedded CPython is missing. Bootstrapping it now...
    call "%BASE_BUILD%\bootstrap.cmd"
    if errorlevel 1 exit /b 3
)

if not exist "%PYTHON%" (
    echo [EnCarve][ERROR] Shared CPython runtime is unavailable.
    exit /b 4
)

if not exist "%BUILD_DIR%build.py" (
    echo [EnCarve][ERROR] build.py is missing.
    exit /b 5
)

"%PYTHON%" "%BUILD_DIR%build.py" --repo-root "%REPO_ROOT%" %*
exit /b %ERRORLEVEL%

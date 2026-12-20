@echo off
setlocal EnableExtensions DisableDelayedExpansion

rem EnCarve build/deploy/package orchestrator.
rem Default: build every available module (Base is mandatory).
rem --starter: build/deploy only Base + MSYS2 + Python.
rem --package: package after build and deployment.
rem --package-only: package existing staged builds without build/deploy.

set "REPO_ROOT=%~dp0"
for %%I in ("%REPO_ROOT%.") do set "REPO_ROOT=%%~fI"
set "FULL_ARGS="
set "STARTER=0"
set "PACKAGE=0"
set "PACKAGE_ONLY=0"

:parse_args
if "%~1"=="" goto args_done
if /i "%~1"=="--full" (
    if defined FULL_ARGS goto invalid_args
    set "FULL_ARGS=--full"
    shift
    goto parse_args
)
if /i "%~1"=="--starter" (
    if "%STARTER%"=="1" goto invalid_args
    set "STARTER=1"
    shift
    goto parse_args
)
if /i "%~1"=="--package" (
    if "%PACKAGE%"=="1" goto invalid_args
    set "PACKAGE=1"
    shift
    goto parse_args
)
if /i "%~1"=="--package-only" (
    if "%PACKAGE_ONLY%"=="1" goto invalid_args
    set "PACKAGE_ONLY=1"
    shift
    goto parse_args
)
goto invalid_args

:args_done
if "%PACKAGE%"=="1" if "%PACKAGE_ONLY%"=="1" goto invalid_args
if "%PACKAGE_ONLY%"=="1" if defined FULL_ARGS goto invalid_args

pushd "%REPO_ROOT%" >nul
if errorlevel 1 (echo [EnCarve][ERROR] Could not enter repository root.& exit /b 2)

set "BASE_PYTHON=%REPO_ROOT%\Builders\EnCarve-Base\Build\runtime\python.exe"
set "SELECTION_SCRIPT=%REPO_ROOT%\Packager\Invoke-BuildAllSelection.ps1"
set "PACKAGER_BOOTSTRAP=%REPO_ROOT%\Packager\bootstrap.py"

if "%PACKAGE_ONLY%"=="1" goto package_only

if not exist "Builders\EnCarve-Base\Build\Build.cmd" (
    echo [EnCarve][ERROR] Required EnCarve-Base builder is missing.
    set "RC=2"
    goto failed
)
if not exist "Deploy.cmd" (
    echo [EnCarve][ERROR] Deploy.cmd is missing.
    set "RC=2"
    goto failed
)
if not exist "%SELECTION_SCRIPT%" (
    echo [EnCarve][ERROR] Starter selection helper is missing: %SELECTION_SCRIPT%
    set "RC=2"
    goto failed
)
if "%STARTER%"=="1" (
    if not exist "Builders\EnCarve-MSYS2\Build\Build.cmd" (
        echo [EnCarve][ERROR] Starter Pack requires the EnCarve-MSYS2 builder.
        set "RC=2"
        goto failed
    )
    if not exist "Builders\EnCarve-Python\Build\Build.cmd" (
        echo [EnCarve][ERROR] Starter Pack requires the EnCarve-Python builder.
        set "RC=2"
        goto failed
    )
)
if "%PACKAGE%"=="1" if not exist "%PACKAGER_BOOTSTRAP%" (
    echo [EnCarve][ERROR] Packager bootstrap is missing.
    set "RC=2"
    goto failed
)

echo.
echo ============================================================
echo  EnCarve Build ^> Deploy ^> Optional Package
if "%STARTER%"=="1" (echo  Selection: RECOMMENDED STARTER) else (echo  Selection: ALL AVAILABLE MODULES)
if defined FULL_ARGS (echo  Build mode: FULL) else (echo  Build mode: MINIMAL)
echo ============================================================

echo [1/6] Building EnCarve-Base...
call "Builders\EnCarve-Base\Build\Build.cmd" build --repo-root "%REPO_ROOT%" %FULL_ARGS%
if errorlevel 1 goto step_failed

if "%STARTER%"=="1" goto build_starter_optional

echo [2/6] Checking optional EnCarve-MSYS2 builder...
call :BuildOptional "EnCarve-MSYS2" "Builders\EnCarve-MSYS2\Build\Build.cmd"
if errorlevel 1 goto step_failed
call :BuildOptional "EnCarve-Python" "Builders\EnCarve-Python\Build\Build.cmd"
if errorlevel 1 goto step_failed
call :BuildOptional "EnCarve-ToolChains" "Builders\EnCarve-ToolChains\Build\Build.cmd"
if errorlevel 1 goto step_failed
call :BuildOptional "EnCarve-DotNet" "Builders\EnCarve-DotNet\Build\Build.cmd"
if errorlevel 1 goto step_failed

echo [5/6] Deploying all available staged modules...
call "Deploy.cmd"
if errorlevel 1 goto step_failed
goto package_if_requested

:build_starter_optional
echo [2/6] Building required Starter Pack module: EnCarve-MSYS2...
call "Builders\EnCarve-MSYS2\Build\Build.cmd" build %FULL_ARGS%
if errorlevel 1 goto step_failed
echo [3/6] Building required Starter Pack module: EnCarve-Python...
call "Builders\EnCarve-Python\Build\Build.cmd" build %FULL_ARGS%
if errorlevel 1 goto step_failed

echo [5/6] Deploying only Base + MSYS2 + Python...
if "%PACKAGE%"=="1" (
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SELECTION_SCRIPT%" -Starter -Deploy -Package
    if errorlevel 1 goto step_failed
    goto success
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SELECTION_SCRIPT%" -Starter -Deploy
if errorlevel 1 goto step_failed
goto success

:package_if_requested
if not "%PACKAGE%"=="1" goto success
if not exist "%BASE_PYTHON%" (
    echo [EnCarve][ERROR] Shared CPython runtime is missing: %BASE_PYTHON%
    set "RC=2"
    goto failed
)
echo [6/6] Packaging all available staged modules...
"%BASE_PYTHON%" "%PACKAGER_BOOTSTRAP%"
if errorlevel 1 goto step_failed
goto success

:package_only
if not exist "%BASE_PYTHON%" (
    echo [EnCarve][ERROR] Package-only requires the existing Base CPython runtime: %BASE_PYTHON%
    set "RC=2"
    goto failed
)
if not exist "%PACKAGER_BOOTSTRAP%" (
    echo [EnCarve][ERROR] Packager bootstrap is missing.
    set "RC=2"
    goto failed
)
if not exist "Build-Output\Staging\" (
    echo [EnCarve][ERROR] No staging directory exists. Build modules before packaging.
    set "RC=2"
    goto failed
)
if "%STARTER%"=="1" (
    echo Packaging existing Starter Pack staging only. No builders or deployment will run.
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SELECTION_SCRIPT%" -Starter -Package
    if errorlevel 1 goto step_failed
) else (
    echo Packaging existing staged modules only. No builders or deployment will run.
    "%BASE_PYTHON%" "%PACKAGER_BOOTSTRAP%"
    if errorlevel 1 goto step_failed
)
goto success

:BuildOptional
if not exist "%~2" (
    echo [SKIPPED] %~1 builder is unavailable.
    exit /b 0
)
echo [BUILD] %~1...
call "%~2" build %FULL_ARGS%
if errorlevel 1 (
    echo [EnCarve][ERROR] Available optional builder failed: %~1
    exit /b 1
)
exit /b 0

:invalid_args
echo [EnCarve][ERROR] Invalid or conflicting arguments: %*
echo Usage: Build-All.cmd [--full] [--starter] [--package ^| --package-only]
exit /b 2

:step_failed
set "RC=%ERRORLEVEL%"
echo.
echo [EnCarve][ERROR] A build, deployment, or packaging step failed.
:failed
echo [EnCarve] Stopping. Later steps were not executed.
popd
exit /b %RC%

:success
echo.
echo ============================================================
echo  EnCarve workflow completed successfully.
echo ============================================================
popd
exit /b 0

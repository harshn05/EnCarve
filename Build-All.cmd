@echo off
setlocal EnableExtensions DisableDelayedExpansion

rem EnCarve full build -> deploy -> package orchestrator.
rem Default: Minimal build for every module. Optional: --full.
set "REPO_ROOT=%~dp0"
for %%I in ("%REPO_ROOT%.") do set "REPO_ROOT=%%~fI"
set "FULL_ARGS="
if "%~1"=="" goto arguments_done
if /i "%~1"=="--full" if "%~2"=="" goto enable_full
echo [EnCarve][ERROR] Unknown argument: %*
echo Usage: Build-All.cmd [--full]
exit /b 2
:enable_full
set "FULL_ARGS=--full"
:arguments_done

pushd "%REPO_ROOT%" >nul
if errorlevel 1 (echo [EnCarve][ERROR] Could not enter repository root.& exit /b 2)
for %%F in (
    "Builders\EnCarve-Base\Build\Build.cmd"
    "Builders\EnCarve-MSYS2\Build\Build.cmd"
    "Builders\EnCarve-Python\Build\Build.cmd"
    "Builders\EnCarve-ToolChains\Build\Build.cmd"
    "Builders\EnCarve-DotNet\Build\Build.cmd"
    "Deploy.cmd"
    "Packager\bootstrap.py"
) do if not exist "%%~F" (echo [EnCarve][ERROR] Required file is missing: %%~F& popd& exit /b 2)

echo.
echo ============================================================
echo  EnCarve Build ^> Deploy ^> Package
if defined FULL_ARGS (echo  Build mode: FULL) else (echo  Build mode: MINIMAL)
echo ============================================================

echo [1/7] Building EnCarve-Base...
call "Builders\EnCarve-Base\Build\Build.cmd" build --repo-root "%REPO_ROOT%" %FULL_ARGS%
if errorlevel 1 goto step_failed

echo [2/7] Building EnCarve-MSYS2...
call "Builders\EnCarve-MSYS2\Build\Build.cmd" build %FULL_ARGS%
if errorlevel 1 goto step_failed

echo [3/7] Building EnCarve-Python...
call "Builders\EnCarve-Python\Build\Build.cmd" build %FULL_ARGS%
if errorlevel 1 goto step_failed

echo [4/7] Building EnCarve-ToolChains...
call "Builders\EnCarve-ToolChains\Build\Build.cmd" build %FULL_ARGS%
if errorlevel 1 goto step_failed

echo [5/7] Building EnCarve-DotNet...
call "Builders\EnCarve-DotNet\Build\Build.cmd" build %FULL_ARGS%
if errorlevel 1 goto step_failed

echo [6/7] Deploying EnCarve...
call "Deploy.cmd"
if errorlevel 1 goto step_failed

echo [7/7] Preparing tools and packaging EnCarve...
set "BASE_PYTHON=%REPO_ROOT%\Builders\EnCarve-Base\Build\runtime\python.exe"
if not exist "%BASE_PYTHON%" (echo [EnCarve][ERROR] Shared CPython runtime is missing after the Base build.& set "RC=2"& goto failed)
"%BASE_PYTHON%" "Packager\bootstrap.py"
if errorlevel 1 goto step_failed

echo.
echo ============================================================
echo  EnCarve build, deployment and packaging completed.
echo ============================================================
popd
exit /b 0

:step_failed
set "RC=%ERRORLEVEL%"
echo.
echo [EnCarve][ERROR] A build, deployment, or packaging step failed.
:failed
echo [EnCarve] Stopping. Later steps were not executed.
popd
exit /b %RC%

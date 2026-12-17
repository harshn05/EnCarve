@echo off

REM ============================================================
REM EnCarve - Resolve ToolChains module
REM
REM Resolution priority:
REM   1. ENCARVE_MODULE_TOOLCHAINS_DIR from EnCarve-Modules.cmd
REM   2. Traditional EnCarve-ToolChains directory
REM   3. Traditional EnCarve-ToolChains.iso
REM
REM This helper intentionally does not use SETLOCAL. The resolved
REM ENCARVE_TOOLCHAINS variable must remain available to its caller.
REM ============================================================

if not defined ENCARVE (
    echo [EnCarve] ERROR: ENCARVE is not defined.
    exit /b 1
)

set "ENCARVE_TOOLCHAINS="

REM ------------------------------------------------------------
REM Path-based deployment map
REM ------------------------------------------------------------

if defined ENCARVE_MODULE_TOOLCHAINS_DIR (
    if exist "%ENCARVE_MODULE_TOOLCHAINS_DIR%\." (
        set "ENCARVE_TOOLCHAINS=%ENCARVE_MODULE_TOOLCHAINS_DIR%"
        goto ToolChainsResolved
    )

    echo [EnCarve] ERROR: Configured ToolChains module directory does not exist:
    echo          %ENCARVE_MODULE_TOOLCHAINS_DIR%
    exit /b 1
)

REM ------------------------------------------------------------
REM Legacy folder / ISO deployment
REM ------------------------------------------------------------

set "ENCARVE_TOOLCHAINS_DIR=%ENCARVE%\EnCarve-ToolChains"
set "ENCARVE_TOOLCHAINS_ISO=%ENCARVE%\EnCarve-ToolChains.iso"

if not exist "%ENCARVE%\EnCarve.cmd" (
    echo [EnCarve] ERROR: EnCarve.cmd not found:
    echo          %ENCARVE%\EnCarve.cmd
    exit /b 1
)

for /f "delims=" %%I in ('call "%ENCARVE%\EnCarve.cmd" LocateEnvironment "%ENCARVE_TOOLCHAINS_DIR%" "%ENCARVE_TOOLCHAINS_ISO%" "EnCarve-ToolChains"') do (
    set "ENCARVE_TOOLCHAINS=%%I"
)

if not defined ENCARVE_TOOLCHAINS (
    echo [EnCarve] ERROR: ToolChains environment could not be located.
    exit /b 1
)

:ToolChainsResolved
exit /b 0

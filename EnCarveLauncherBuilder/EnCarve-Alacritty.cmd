@echo off
setlocal

REM ============================================================
REM EnCarve Alacritty Launcher
REM ============================================================

for %%I in ("%~dp0") do set "ENCARVE=%%~fI"

REM Load deployed module paths when available. Older folder/ISO
REM installations continue to use the original relative layout.
if exist "%ENCARVE%\EnCarve-Modules.cmd" call "%ENCARVE%\EnCarve-Modules.cmd"
if defined ENCARVE_MODULE_BASE_DIR (
    set "ENCARVE_BASE_DIR=%ENCARVE_MODULE_BASE_DIR%"
) else (
    set "ENCARVE_BASE_DIR=%ENCARVE%\EnCarve-Base"
)
set "ENCARVE_BASE_ISO=%ENCARVE%\EnCarve-Base.iso"

for /f "delims=" %%I in ('call "%ENCARVE%\EnCarve.cmd" LocateEnvironment "%ENCARVE_BASE_DIR%" "%ENCARVE_BASE_ISO%" "EnCarve-Base"') do (
    set "ENCARVE_BASE=%%I"
)

if not defined ENCARVE_BASE (
    echo ERROR: EnCarve-Base could not be located.
    pause
    exit /b 1
)

set "ALACRITTY=%ENCARVE_BASE%\alacritty"
set "STARTDIR=%USERPROFILE%\Desktop"
call "%ENCARVE_BASE%\_Toolchains\loadMesloFonts.cmd"
if errorlevel 1 (
    echo ERROR: Font initialization failed.
    pause
    exit /b 1
)

call "%ALACRITTY%\launch.exe"

endlocal

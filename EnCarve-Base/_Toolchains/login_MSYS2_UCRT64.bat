@echo off
setlocal

REM ============================================================
REM EnCarve - MSYS2 UCRT64 Launcher
REM
REM Usage:
REM   login_MSYS2_UCRT64
REM       Normal MSYS2 UCRT64
REM
REM   login_MSYS2_UCRT64 python
REM       MSYS2 UCRT64 + WinPython
REM ============================================================

echo.
echo [EnCarve] Initializing MSYS2 UCRT64 environment...
echo.

REM ============================================================
REM EnCarve / MSYS2 paths
REM ============================================================

REM Import deployment paths when running from a path-based deployment.
REM If no module config exists, preserve the original folder/ISO layout.
if exist "%ENCARVE%\EnCarve-Modules.cmd" call "%ENCARVE%\EnCarve-Modules.cmd"
if defined ENCARVE_MODULE_MSYS2_DIR (
    set "ENCARVE_MSYS2_DIR=%ENCARVE_MODULE_MSYS2_DIR%"
) else (
    set "ENCARVE_MSYS2_DIR=%ENCARVE%\EnCarve-MSYS2"
)
set "ENCARVE_MSYS2_ISO=%ENCARVE%\EnCarve-MSYS2.iso"

REM ============================================================
REM Locate MSYS2
REM ============================================================

for /f "delims=" %%I in ('
    call "%ENCARVE%\EnCarve.cmd" LocateEnvironment ^
        "%ENCARVE_MSYS2_DIR%" ^
        "%ENCARVE_MSYS2_ISO%" ^
        "EnCarve-MSYS2"
') do (
    set "ENCARVE_MSYS2=%%I"
)

if errorlevel 1 (
    echo.
    echo [EnCarve] MSYS2 environment could not be located.
    exit /b 1
)

if not defined ENCARVE_MSYS2 (
    echo.
    echo ERROR: Could not determine MSYS2 path.
    exit /b 1
)

echo.
echo [EnCarve] MSYS2 environment ready.
echo [EnCarve] Location:
echo          %ENCARVE_MSYS2%

REM ============================================================
REM MSYS2 UCRT64 environment
REM ============================================================

echo.
echo [EnCarve] Configuring MSYS2 UCRT64 environment...
::set "ConEmuANSI="
set "MSYSTEM=UCRT64"
set "MINGW_PREFIX=/ucrt64"
set "MSYSTEM_PREFIX=/ucrt64"
set "MINGW_PACKAGE_PREFIX=mingw-w64-ucrt-x86_64"

set "MSYS2_PATH_TYPE=inherit"

set "PKG_CONFIG_PATH=/ucrt64/lib/pkgconfig:/ucrt64/share/pkgconfig"
set "PKG_CONFIG_SYSTEM_LIBRARY_PATH=/ucrt64/lib"
set "PKG_CONFIG_SYSTEM_INCLUDE_PATH=/ucrt64/include"

set "PATH=%ENCARVE_MSYS2%\ucrt64\bin;%ENCARVE_MSYS2%\usr\bin;%PATH%"

REM ============================================================
REM Writable runtime state
REM ============================================================

REM ENCARVETEMP is initialized by EnCarve.cmd.
set "HOME=%ENCARVETEMP%\msys2home"

echo [EnCarve] Writable runtime:
echo          %ENCARVETEMP%
echo [EnCarve] MSYS2 HOME:
echo          %HOME%

REM ============================================================
REM Start MSYS2
REM ============================================================

echo.
echo [EnCarve] Starting MSYS2 UCRT64...

if /i "%~1"=="python" (
    echo [EnCarve] Python integration requested.
    echo [EnCarve] Starting MSYS2 and loading WinPython...
    echo.
    "%ENCARVE_MSYS2%\usr\bin\bash.exe" --login -i -c "loadenv_WinPython; exec bash --login -i"
) else (
    echo.
    "%ENCARVE_MSYS2%\usr\bin\bash.exe" --login -i
)

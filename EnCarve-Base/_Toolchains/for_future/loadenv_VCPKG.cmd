
@echo off
setlocal EnableExtensions

REM ============================================================
REM EnCarve - VCPKG Environment
REM
REM Responsibilities:
REM   1. Locate EnCarve-VCPKG directory or ISO
REM   2. Resolve the actual vcpkg root
REM   3. Load the MSVC environment
REM   4. Set vcpkg defaults for EnCarve MSVC
REM
REM MSVC remains independent of vcpkg.
REM ============================================================

echo.
echo [EnCarve] Locating VCPKG environment...
echo.

REM ------------------------------------------------------------
REM EnCarve root
REM ------------------------------------------------------------

if not defined ENCARVE (
    echo [EnCarve] ERROR: ENCARVE is not defined.
    exit /b 1
)

if not exist "%ENCARVE%\EnCarve.cmd" (
    echo [EnCarve] ERROR: EnCarve.cmd not found.
    echo          Expected: %ENCARVE%\EnCarve.cmd
    exit /b 1
)

REM ------------------------------------------------------------
REM Locate live directory or ISO
REM ------------------------------------------------------------

set "ENCARVE_VCPKG_DIR=%ENCARVE%\EnCarve-VCPKG"
set "ENCARVE_VCPKG_ISO=%ENCARVE%\EnCarve-VCPKG.iso"
set "ENCARVE_VCPKG="

for /f "delims=" %%I in ('
    call "%ENCARVE%\EnCarve.cmd" LocateEnvironment ^
        "%ENCARVE_VCPKG_DIR%" ^
        "%ENCARVE_VCPKG_ISO%" ^
        "EnCarve-VCPKG"
') do (
    set "ENCARVE_VCPKG=%%I"
)

if not defined ENCARVE_VCPKG (
    echo.
    echo [EnCarve] ERROR: VCPKG environment could not be located.
    exit /b 1
)

REM ------------------------------------------------------------
REM Resolve actual vcpkg repository root
REM ------------------------------------------------------------

set "VCPKG_ROOT=%ENCARVE_VCPKG%\vcpkg"

if not exist "%VCPKG_ROOT%\vcpkg.exe" (
    echo.
    echo [EnCarve] ERROR: vcpkg.exe not found.
    echo [EnCarve] Expected:
    echo          %VCPKG_ROOT%\vcpkg.exe
    exit /b 1
)

if not exist "%VCPKG_ROOT%\triplets\x64-encarve-msvc.cmake" (
    echo.
    echo [EnCarve] ERROR: EnCarve target triplet not found.
    echo          %VCPKG_ROOT%\triplets\x64-encarve-msvc.cmake
    exit /b 1
)

if not exist "%VCPKG_ROOT%\triplets\encarve-msvc.cmake" (
    echo.
    echo [EnCarve] ERROR: MSVC chainload toolchain not found.
    echo          %VCPKG_ROOT%\triplets\encarve-msvc.cmake
    exit /b 1
)

REM ------------------------------------------------------------
REM Load the existing MSVC environment
REM ------------------------------------------------------------

echo [EnCarve] VCPKG module:
echo          %ENCARVE_VCPKG%
echo.
echo [EnCarve] VCPKG root:
echo          %VCPKG_ROOT%
echo.

if not exist "%~dp0loadenv_MSVC.cmd" (
    echo [EnCarve] ERROR: loadenv_MSVC.cmd not found.
    echo          Expected: %~dp0loadenv_MSVC.cmd
    exit /b 1
)

echo [EnCarve] Loading MSVC environment...
echo.

call "%~dp0loadenv_MSVC.cmd"

if errorlevel 1 (
    echo.
    echo [EnCarve] ERROR: MSVC initialization failed.
    exit /b 1
)

REM ------------------------------------------------------------
REM VCPKG defaults
REM ------------------------------------------------------------

set "VCPKG_DEFAULT_TRIPLET=x64-encarve-msvc"
set "VCPKG_DEFAULT_HOST_TRIPLET=x64-encarve-msvc"

REM Prefer this module's vcpkg executable.

set "PATH=%VCPKG_ROOT%;%PATH%"

REM ------------------------------------------------------------
REM Status
REM ------------------------------------------------------------

echo.
echo ------------------------------------------------------------
echo   EnCarve :: VCPKG
echo ------------------------------------------------------------
echo   VCPKG Root : %VCPKG_ROOT%
echo   Target     : %VCPKG_DEFAULT_TRIPLET%
echo   Host       : %VCPKG_DEFAULT_HOST_TRIPLET%
echo   Compiler   : %VCToolsVersion%
echo   SDK        : %WindowsSDKVersion%
echo ------------------------------------------------------------
echo.
echo [EnCarve] VCPKG environment ready.
echo.
echo [EnCarve] Example:
echo          vcpkg install muparser
echo.

REM ------------------------------------------------------------
REM Export environment beyond SETLOCAL
REM ------------------------------------------------------------

endlocal & (
    set "ENCARVE_VCPKG=%ENCARVE_VCPKG%"
    set "VCPKG_ROOT=%VCPKG_ROOT%"
    set "VCPKG_DEFAULT_TRIPLET=%VCPKG_DEFAULT_TRIPLET%"
    set "VCPKG_DEFAULT_HOST_TRIPLET=%VCPKG_DEFAULT_HOST_TRIPLET%"
    set "PATH=%PATH%"
    set "INCLUDE=%INCLUDE%"
    set "LIB=%LIB%"
    set "LIBPATH=%LIBPATH%"
    set "VCINSTALLDIR=%VCINSTALLDIR%"
    set "VCToolsInstallDir=%VCToolsInstallDir%"
    set "VCToolsVersion=%VCToolsVersion%"
    set "WindowsSdkDir=%WindowsSdkDir%"
    set "WindowsSDKVersion=%WindowsSDKVersion%"
    set "VSCMD_ARG_HOST_ARCH=%VSCMD_ARG_HOST_ARCH%"
    set "VSCMD_ARG_TGT_ARCH=%VSCMD_ARG_TGT_ARCH%"
    set "CC=%CC%"
    set "CXX=%CXX%"
)


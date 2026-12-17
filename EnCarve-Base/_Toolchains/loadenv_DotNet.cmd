@echo off
setlocal EnableExtensions

echo.
echo [EnCarve] Locating .NET environment...
echo.

REM ============================================================
REM Resolve EnCarve-DotNet
REM
echo ============================================================

if not defined ENCARVE (
    echo [EnCarve] ERROR: ENCARVE is not defined.
    exit /b 1
)

REM Prefer the path written by Deploy.PS1. Keep the old relative
REM directory and ISO discovery paths for non-deployed layouts.
if exist "%ENCARVE%\EnCarve-Modules.cmd" call "%ENCARVE%\EnCarve-Modules.cmd"

if defined ENCARVE_MODULE_DOTNET_DIR (
    set "ENCARVE_DOTNET_DIR=%ENCARVE_MODULE_DOTNET_DIR%"
) else (
    set "ENCARVE_DOTNET_DIR=%ENCARVE%\EnCarve-DotNet"
)
set "ENCARVE_DOTNET_ISO=%ENCARVE%\EnCarve-DotNet.iso"
set "ENCARVE_DOTNET="

for /f "delims=" %%I in ('
    call "%ENCARVE%\EnCarve.cmd" LocateEnvironment ^
        "%ENCARVE_DOTNET_DIR%" ^
        "%ENCARVE_DOTNET_ISO%" ^
        "EnCarve-DotNet"
') do (
    set "ENCARVE_DOTNET=%%I"
)

if errorlevel 1 (
    echo.
    echo [EnCarve] ERROR: .NET environment could not be located.
    exit /b 1
)

if not defined ENCARVE_DOTNET (
    echo.
    echo [EnCarve] ERROR: Could not determine .NET module path.
    exit /b 1
)

REM ============================================================
REM Validate the portable SDK
REM ============================================================

set "DOTNET_ROOT=%ENCARVE_DOTNET%"

if not exist "%DOTNET_ROOT%\dotnet.exe" (
    echo.
    echo [EnCarve] ERROR: dotnet.exe not found.
    echo [EnCarve] Expected:
    echo          %DOTNET_ROOT%\dotnet.exe
    exit /b 1
)

if not exist "%DOTNET_ROOT%\sdk\" (
    echo.
    echo [EnCarve] ERROR: .NET SDK directory not found.
    echo [EnCarve] Expected:
    echo          %DOTNET_ROOT%\sdk
    exit /b 1
)

echo [EnCarve] .NET installation:
echo          %DOTNET_ROOT%
echo.

REM ============================================================
REM Configure .NET environment
REM ============================================================

set "DOTNET_ROOT_X64=%DOTNET_ROOT%"
set "DOTNET_MULTILEVEL_LOOKUP=0"
set "DOTNET_CLI_TELEMETRY_OPTOUT=1"
set "DOTNET_NOLOGO=1"
set "DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1"

REM Keep SDK and NuGet packages inside the selected EnCarve module.
REM NuGet HTTP cache is disposable; scratch remains user-local.
set "NUGET_ROOT=%DOTNET_ROOT%\NuGet"
set "NUGET_PACKAGES=%NUGET_ROOT%\Packages"
set "NUGET_HTTP_CACHE_PATH=%NUGET_ROOT%\HttpCache"
set "NUGET_PLUGINS_CACHE_PATH=%NUGET_ROOT%\PluginsCache"
set "NUGET_SCRATCH=%LOCALAPPDATA%\NuGet\Scratch"

if not exist "%NUGET_PACKAGES%" mkdir "%NUGET_PACKAGES%"
if not exist "%NUGET_HTTP_CACHE_PATH%" mkdir "%NUGET_HTTP_CACHE_PATH%"
if not exist "%NUGET_PLUGINS_CACHE_PATH%" mkdir "%NUGET_PLUGINS_CACHE_PATH%"
if not exist "%NUGET_SCRATCH%" mkdir "%NUGET_SCRATCH%"

set "PATH=%DOTNET_ROOT%;%PATH%"

REM ============================================================
REM Verify .NET SDK
REM ============================================================

echo [EnCarve] Checking .NET SDK...
echo.

set "DOTNET_VERSION="
for /f "delims=" %%V in ('"%DOTNET_ROOT%\dotnet.exe" --version 2^>^&1') do (
    set "DOTNET_VERSION=%%V"
)

if not defined DOTNET_VERSION (
    echo.
    echo [EnCarve] ERROR: .NET SDK verification failed.
    exit /b 1
)

echo .NET SDK %DOTNET_VERSION%

echo.
echo [EnCarve] Portable NuGet environment enabled.
echo [EnCarve] Packages     : %NUGET_PACKAGES%
echo [EnCarve] HTTP cache   : %NUGET_HTTP_CACHE_PATH%
echo [EnCarve] Plugins cache: %NUGET_PLUGINS_CACHE_PATH%

REM ============================================================
REM Export environment to the calling terminal
REM ============================================================

if not defined ENCARVE_ENV set "ENCARVE_ENV=DotNet"

endlocal & (
    set "ENCARVE_DOTNET=%ENCARVE_DOTNET%"
    set "ENCARVE_ENV=%ENCARVE_ENV%"
    set "DOTNET_ROOT=%DOTNET_ROOT%"
    set "DOTNET_ROOT_X64=%DOTNET_ROOT_X64%"
    set "DOTNET_MULTILEVEL_LOOKUP=%DOTNET_MULTILEVEL_LOOKUP%"
    set "DOTNET_CLI_TELEMETRY_OPTOUT=%DOTNET_CLI_TELEMETRY_OPTOUT%"
    set "DOTNET_NOLOGO=%DOTNET_NOLOGO%"
    set "DOTNET_SKIP_FIRST_TIME_EXPERIENCE=%DOTNET_SKIP_FIRST_TIME_EXPERIENCE%"
    set "NUGET_ROOT=%NUGET_ROOT%"
    set "NUGET_PACKAGES=%NUGET_PACKAGES%"
    set "NUGET_HTTP_CACHE_PATH=%NUGET_HTTP_CACHE_PATH%"
    set "NUGET_PLUGINS_CACHE_PATH=%NUGET_PLUGINS_CACHE_PATH%"
    set "NUGET_SCRATCH=%NUGET_SCRATCH%"
    set "PATH=%PATH%"
)

REM ============================================================
REM .NET command aliases
REM ============================================================

doskey dotnetinfo=dotnet --info
doskey dotnetsdks=dotnet --list-sdks
doskey dotnetruntimes=dotnet --list-runtimes

echo.
echo %CYAN%  --------------------------------------------------------------------%RESET%
echo.
echo %CYAN%                         ENCARVE - %ENCARVE_ENV%%RESET%
echo.
echo %WHITE%                         .NET SDK  : %DOTNET_ROOT%%RESET%
echo %WHITE%                         Version   : %DOTNET_VERSION%%RESET%
echo.
echo %GREEN%                       .NET environment ready%RESET%
echo.
echo %CYAN%  Location:%RESET% %WHITE%%DOTNET_ROOT%%RESET%
echo.
echo %CYAN%  --------------------------------------------------------------------%RESET%
echo.

exit /b 0

@echo off

REM ============================================================
REM EnCarve - Python Launcher
REM ============================================================

echo.
echo [EnCarve] Initializing WinPython environment...
echo.

REM ============================================================
REM EnCarve / Python paths
REM ============================================================

REM Import deployment paths when running from a path-based deployment.
REM If no module config exists, preserve the original folder/ISO layout.
if exist "%ENCARVE%\EnCarve-Modules.cmd" call "%ENCARVE%\EnCarve-Modules.cmd"
if defined ENCARVE_MODULE_PYTHON_DIR (
    set "ENCARVE_PYTHON_DIR=%ENCARVE_MODULE_PYTHON_DIR%"
) else (
    set "ENCARVE_PYTHON_DIR=%ENCARVE%\EnCarve-Python"
)
set "ENCARVE_PYTHON_ISO=%ENCARVE%\EnCarve-Python.iso"

REM ============================================================
REM Locate Python
REM ============================================================

for /f "delims=" %%I in ('
    call "%ENCARVE%\EnCarve.cmd" LocateEnvironment ^
        "%ENCARVE_PYTHON_DIR%" ^
        "%ENCARVE_PYTHON_ISO%" ^
        "EnCarve-Python"
') do (
    set "ENCARVE_PYTHON=%%I"
)

if errorlevel 1 (
    echo.
    echo [EnCarve] Python environment could not be located.
    exit /b 1
)

if not defined ENCARVE_PYTHON (
    echo.
    echo ERROR: Could not determine Python path.
    exit /b 1
)

echo.
echo [EnCarve] Python environment ready.
echo [EnCarve] Location:
echo          %ENCARVE_PYTHON%

REM ============================================================
REM Python executable
REM ============================================================

echo.
echo [EnCarve] Checking Python executable...

set "ENCARVE_PYTHON_EXE=%ENCARVE_PYTHON%\python\python.exe"

if not exist "%ENCARVE_PYTHON_EXE%" (
    echo [EnCarve] Python executable not found.
    echo.
    echo ERROR: Expected:
    echo        %ENCARVE_PYTHON_EXE%
    exit /b 1
)

echo [EnCarve] Python executable found.

REM ============================================================
REM Python development environment
REM ============================================================

echo.
echo [EnCarve] Configuring Python development environment...

set "PYTHONHOME=%ENCARVE_PYTHON%\python"
set "PYTHON_INCLUDE_DIR=%PYTHONHOME%\include"
set "PYTHON_LIBRARY=%PYTHONHOME%\libs\python314.lib"
set "PYTHON_PATH=%PYTHONHOME%"
set "PYTHON_LIB=%PYTHONHOME%\libs"
set "PYTHON_VERSION=314"

set "INCLUDE=%PYTHONHOME%\include;%INCLUDE%"
set "LIB=%PYTHONHOME%\libs;%LIB%"

call "%ENCARVE_PYTHON%\scripts\env.bat"
if errorlevel 1 (
    echo.
    echo ERROR: WinPython environment initialization failed.
    exit /b 1
)

set "PATH=%PYTHONHOME%;%PYTHONHOME%\Scripts;%PATH%"

REM ============================================================
REM Verify
REM ============================================================

echo.
echo [EnCarve] Verifying Python installation...

set "PYTHON_FULL_VERSION="

for /f "delims=" %%V in ('"%ENCARVE_PYTHON_EXE%" --version 2^>^&1') do (
    set "PYTHON_FULL_VERSION=%%V"
)

if not defined PYTHON_FULL_VERSION (
    echo.
    echo ERROR: Python verification failed.
    exit /b 1
)

echo %PYTHON_FULL_VERSION%

echo.
echo [EnCarve] Python environment loaded successfully.

REM ============================================================
REM EnCarve - Python Environment Banner
REM ============================================================

if not defined ENCARVE_ENV set "ENCARVE_ENV=Python"

echo.
echo %CYAN%  --------------------------------------------------------------------%RESET%
echo.
echo %CYAN%                        ENCARVE - %ENCARVE_ENV%%RESET%
echo.
echo %WHITE%                         %PYTHON_FULL_VERSION%%RESET%
echo %GREEN%                    Python environment ready%RESET%
echo.
echo %CYAN%  Location:%RESET% %WHITE%%ENCARVE_PYTHON%%RESET%
echo.
echo %CYAN%  --------------------------------------------------------------------%RESET%
echo.

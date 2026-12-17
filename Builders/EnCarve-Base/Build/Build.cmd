@echo off
setlocal EnableExtensions
set "BUILD_DIR=%~dp0"
set "PYTHON=%BUILD_DIR%runtime\python.exe"

if not exist "%PYTHON%" (
    echo [EnCarve] Shared embedded CPython is missing. Bootstrapping it now...
    call "%BUILD_DIR%bootstrap.cmd"
    if errorlevel 1 exit /b 3
)
if not exist "%PYTHON%" (echo [EnCarve][ERROR] runtime\python.exe was not created.& exit /b 4)
if not exist "%BUILD_DIR%build.py" (echo [EnCarve][ERROR] build.py is missing.& exit /b 5)
"%PYTHON%" "%BUILD_DIR%build.py" %*
exit /b %ERRORLEVEL%

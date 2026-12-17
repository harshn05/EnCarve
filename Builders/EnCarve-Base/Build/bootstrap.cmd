@echo off
setlocal EnableExtensions EnableDelayedExpansion

rem Shared builder-only CPython bootstrap. No system Python or PowerShell required.
set "PYTHON_VERSION=3.14.11"
set "PYTHON_MM=314"
set "ARCHIVE_NAME=python-%PYTHON_VERSION%-embed-amd64.zip"
set "DOWNLOAD_URL=https://www.python.org/ftp/python/%PYTHON_VERSION%/%ARCHIVE_NAME%"
set "EXPECTED_SHA256=52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964"

set "BUILD_DIR=%~dp0"
for %%I in ("%BUILD_DIR%..\..\..") do set "REPO_ROOT=%%~fI"
set "OUTPUT_DIR=%REPO_ROOT%\Build-Output"
set "DOWNLOAD_DIR=%OUTPUT_DIR%\Downloads\CPython"
set "ARCHIVE=%DOWNLOAD_DIR%\%ARCHIVE_NAME%"
set "PART_FILE=%ARCHIVE%.part"
set "RUNTIME_DIR=%BUILD_DIR%runtime"
set "TEMP_DIR=%BUILD_DIR%runtime.bootstrap.tmp"
set "BACKUP_DIR=%BUILD_DIR%runtime.bootstrap.backup"
set "PTH_FILE=%TEMP_DIR%\python%PYTHON_MM%._pth"

if exist "%RUNTIME_DIR%\python.exe" goto :validate_existing

:continue_bootstrap
where curl.exe >nul 2>nul || (echo [EnCarve][ERROR] curl.exe is required.& exit /b 10)
if not exist "%SystemRoot%\System32\tar.exe" (echo [EnCarve][ERROR] Windows tar.exe was not found.& exit /b 11)
where certutil.exe >nul 2>nul || (echo [EnCarve][ERROR] certutil.exe is required.& exit /b 12)

if not exist "%DOWNLOAD_DIR%" mkdir "%DOWNLOAD_DIR%" || exit /b 13
if exist "%ARCHIVE%" call :verify_archive
if errorlevel 1 del /q "%ARCHIVE%" 2>nul
if not exist "%ARCHIVE%" (
    del /q "%PART_FILE%" 2>nul
    echo [EnCarve] Downloading CPython %PYTHON_VERSION% embeddable AMD64...
    curl.exe --fail --location --show-error --retry 3 --retry-delay 2 --connect-timeout 30 --output "%PART_FILE%" "%DOWNLOAD_URL%"
    if errorlevel 1 (del /q "%PART_FILE%" 2>nul& echo [EnCarve][ERROR] CPython download failed.& exit /b 14)
    move /y "%PART_FILE%" "%ARCHIVE%" >nul || exit /b 15
    call :verify_archive
    if errorlevel 1 (del /q "%ARCHIVE%" 2>nul& echo [EnCarve][ERROR] CPython SHA-256 verification failed.& exit /b 16)
)

if exist "%TEMP_DIR%" rmdir /s /q "%TEMP_DIR%"
mkdir "%TEMP_DIR%" || exit /b 17
"%SystemRoot%\System32\tar.exe" -xf "%ARCHIVE%" -C "%TEMP_DIR%"
if errorlevel 1 (rmdir /s /q "%TEMP_DIR%"& echo [EnCarve][ERROR] CPython extraction failed.& exit /b 18)

for %%F in (python.exe python%PYTHON_MM%.dll python3.dll python%PYTHON_MM%.zip python%PYTHON_MM%._pth) do (
    if not exist "%TEMP_DIR%\%%F" (rmdir /s /q "%TEMP_DIR%"& echo [EnCarve][ERROR] Extracted runtime is missing %%F.& exit /b 19)
)

findstr.exe /x /c:".." "%PTH_FILE%" >nul 2>nul
if errorlevel 1 >>"%PTH_FILE%" echo ..
"%TEMP_DIR%\python.exe" -c "import sys,ssl,sqlite3,ctypes; assert sys.version_info[:3] == (3,14,11); print(sys.version)"
if errorlevel 1 (rmdir /s /q "%TEMP_DIR%"& echo [EnCarve][ERROR] Extracted CPython failed its smoke test.& exit /b 20)

if exist "%BACKUP_DIR%" rmdir /s /q "%BACKUP_DIR%"
if exist "%RUNTIME_DIR%" move "%RUNTIME_DIR%" "%BACKUP_DIR%" >nul
if errorlevel 1 (rmdir /s /q "%TEMP_DIR%"& echo [EnCarve][ERROR] Could not preserve the previous runtime.& exit /b 21)
move "%TEMP_DIR%" "%RUNTIME_DIR%" >nul
if errorlevel 1 goto :rollback
"%RUNTIME_DIR%\python.exe" -c "import sys,ssl,sqlite3; assert sys.version_info[:3] == (3,14,11)"
if errorlevel 1 goto :rollback
if exist "%BACKUP_DIR%" rmdir /s /q "%BACKUP_DIR%"
echo [EnCarve] CPython %PYTHON_VERSION% installed and verified.
exit /b 0

:validate_existing
"%RUNTIME_DIR%\python.exe" -c "import sys,ssl,sqlite3,ctypes; assert sys.version_info[:3] == (3,14,11)" >nul 2>nul
if errorlevel 1 goto :continue_bootstrap
echo [EnCarve] Shared CPython %PYTHON_VERSION% is already available.
exit /b 0

:verify_archive
set "ACTUAL_SHA256="
for /f "skip=1 tokens=* delims=" %%H in ('certutil.exe -hashfile "%ARCHIVE%" SHA256 2^>nul') do if not defined ACTUAL_SHA256 set "ACTUAL_SHA256=%%H"
set "ACTUAL_SHA256=!ACTUAL_SHA256: =!"
if /i not "!ACTUAL_SHA256!"=="%EXPECTED_SHA256%" exit /b 1
exit /b 0

:rollback
if exist "%RUNTIME_DIR%" rmdir /s /q "%RUNTIME_DIR%"
if exist "%BACKUP_DIR%" move "%BACKUP_DIR%" "%RUNTIME_DIR%" >nul
if exist "%TEMP_DIR%" rmdir /s /q "%TEMP_DIR%"
echo [EnCarve][ERROR] Runtime activation failed; previous runtime restored.
exit /b 23

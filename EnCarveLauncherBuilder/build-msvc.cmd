@echo off
setlocal
cd /d "%~dp0"

REM ------------------------------------------------------------
REM EnCarve Launcher build using Microsoft Visual C++
REM ------------------------------------------------------------

where cl.exe >nul 2>nul
if errorlevel 1 (
    echo ERROR: cl.exe not found in PATH.
    echo Open an MSVC Developer Command Prompt.
    pause
    exit /b 1
)

where link.exe >nul 2>nul
if errorlevel 1 (
    echo ERROR: link.exe not found in PATH.
    pause
    exit /b 1
)

where rc.exe >nul 2>nul
if errorlevel 1 (
    echo ERROR: rc.exe not found in PATH.
    pause
    exit /b 1
)

REM Remove previous build outputs.
if exist EnCarveLauncher.obj del /q EnCarveLauncher.obj
if exist EnCarveLauncher.res del /q EnCarveLauncher.res
if exist EnCarve.exe del /q EnCarve.exe

echo.
echo [1/4] Compiling embedded resources...
rc.exe /nologo /fo EnCarveLauncher.res EnCarveLauncher.rc
if errorlevel 1 goto :failed

echo.
echo [2/4] Compiling C++ launcher with MSVC...
cl.exe /nologo /utf-8 /std:c++17 /O2 /MT /EHsc /W4 /DUNICODE /D_UNICODE ^
    /c EnCarveLauncher.cpp /Fo:EnCarveLauncher.obj
if errorlevel 1 goto :failed

echo.
echo [3/4] Linking EnCarve.exe...
link.exe /NOLOGO /OUT:EnCarve.exe /SUBSYSTEM:CONSOLE /MACHINE:X64 /INCREMENTAL:NO ^
    EnCarveLauncher.obj EnCarveLauncher.res
if errorlevel 1 goto :failed

echo.
echo [4/4] Verifying launcher output...
if not exist "EnCarve.exe" goto :failed
for %%I in ("EnCarve.exe") do if %%~zI LEQ 0 goto :failed

echo.
echo SUCCESS: %CD%\EnCarve.exe
for %%I in (EnCarve.exe) do echo Size: %%~zI bytes
exit /b 0

:failed
echo.
echo BUILD FAILED.
pause
exit /b 1

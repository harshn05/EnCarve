@echo off
setlocal EnableExtensions

echo.
echo [EnCarve] Locating ToolChains environment...
echo.

call "%~dp0resolve_ToolChains.cmd"
if errorlevel 1 exit /b 1

set "CLANG_ROOT=%ENCARVE_TOOLCHAINS%\clang"

if not exist "%CLANG_ROOT%\bin\clang.exe" (
    echo.
    echo [EnCarve] ERROR: Clang environment not found.
    echo [EnCarve] Expected:
    echo          %CLANG_ROOT%\bin\clang.exe
    exit /b 1
)

echo [EnCarve] ToolChains:
echo          %ENCARVE_TOOLCHAINS%
echo [EnCarve] Clang:
echo          %CLANG_ROOT%
echo.
echo [EnCarve] Loading Clang environment...
echo.

set "PATH=%CLANG_ROOT%\bin;%PATH%"
set "CC=%CLANG_ROOT%\bin\clang.exe"
set "CXX=%CLANG_ROOT%\bin\clang++.exe"

echo [EnCarve] Clang environment loaded.
echo.

endlocal & (
    set "ENCARVE_TOOLCHAINS=%ENCARVE_TOOLCHAINS%"
    set "CLANG_ROOT=%CLANG_ROOT%"
    set "PATH=%PATH%"
    set "CC=%CC%"
    set "CXX=%CXX%"
)

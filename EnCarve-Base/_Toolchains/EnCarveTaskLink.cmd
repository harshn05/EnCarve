@echo off
setlocal

set "URI=%~1"
set "ENV=%URI:encarve://=%"

REM Windows passes custom URLs with a trailing slash
if "%ENV:~-1%"=="/" set "ENV=%ENV:~0,-1%"

REM ============================================================
REM Map encarve:// URL -> EnCarve ConEmu Task
REM ============================================================

if /i "%ENV%"=="MSYS2"             set "TASK=EnCarve::MSYS2"
if /i "%ENV%"=="Python"            set "TASK=EnCarve::Python"
if /i "%ENV%"=="MinGW"             set "TASK=EnCarve::MinGW"
if /i "%ENV%"=="MSVC"              set "TASK=EnCarve::MSVC"
if /i "%ENV%"=="ClangMinGW"        set "TASK=EnCarve::ClangMinGW"
if /i "%ENV%"=="ClangMSVC"         set "TASK=EnCarve::ClangMSVC"

if /i "%ENV%"=="Python+MSYS2"      set "TASK=EnCarve::Python+MSYS2"
if /i "%ENV%"=="Python+MinGW"      set "TASK=EnCarve::Python+MinGW"
if /i "%ENV%"=="Python+MSVC"       set "TASK=EnCarve::Python+MSVC"
if /i "%ENV%"=="Python+ClangMSVC"  set "TASK=EnCarve::Python+ClangMSVC"
if /i "%ENV%"=="Python+ClangMinGW" set "TASK=EnCarve::Python+ClangMinGW"

if not defined TASK (
    echo ERROR: Unknown EnCarve environment: [%ENV%]
    pause
    exit /b 1
)

set "CONEMUC=%~dp0../conemu/ConEmu/ConEmuC.exe"

if not exist "%CONEMUC%" (
    echo ERROR: ConEmuC.exe not found:
    echo %CONEMUC%
    pause
    exit /b 1
)

echo Launching: %TASK%

REM EXACT syntax already proven to work from PowerShell:
"%CONEMUC%" -GuiMacro:0 Task(^"%TASK%^")

endlocal
exit /b 0
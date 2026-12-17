@echo off
rem EnCarve new-tab menu: pick an environment for this tab.
rem Runs in the same pane, so the environment stays loaded after init.
chcp 65001 >nul

set "ENCARVE_TAB_NAMES=MSYS2 Python MinGW MSVC ClangMinGW ClangMSVC Python+MSYS2 Python+MinGW Python+MSVC Python+ClangMinGW Python+ClangMSVC"

echo.
echo   Open which environment in this tab?
echo.
echo     1  MSYS2                 Alt+M
echo     2  Python                Alt+P
echo     3  MinGW                 Alt+G
echo     4  MSVC                  Alt+V
echo     5  ClangMinGW            Alt+1
echo     6  ClangMSVC             Alt+2
echo     7  Python+MSYS2          Alt+Shift+M
echo     8  Python+MinGW          Alt+Shift+G
echo     9  Python+MSVC           Alt+Shift+V
echo     0  Python+ClangMinGW     Alt+Shift+1
echo     A  Python+ClangMSVC      Alt+Shift+2
echo.
echo     D  Default EnCarve shell
echo.
choice /c 1234567890AD /n /m "  Press a key: "
set "ENCARVE_TAB_PICK=%errorlevel%"

set "ENCARVE_TAB_ENV="
if %ENCARVE_TAB_PICK% lss 12 for /f "tokens=%ENCARVE_TAB_PICK%" %%e in ("%ENCARVE_TAB_NAMES%") do set "ENCARVE_TAB_ENV=%%e"

set "ENCARVE_TAB_TITLE=EnCarve"
if defined ENCARVE_TAB_ENV set "ENCARVE_TAB_TITLE=%ENCARVE_TAB_ENV%"

where zellij >nul 2>&1 || set "PATH=%PATH%;%ALACRITTY%"
zellij action rename-tab "%ENCARVE_TAB_TITLE%" >nul 2>&1

if defined ENCARVE_TAB_ENV (
    call "%ENCARVE%\EnCarve.cmd" TerminalInit %ENCARVE_TAB_ENV%
) else (
    call "%ENCARVE%\EnCarve.cmd" TerminalInit
)

set "ENCARVE_TAB_NAMES=" & set "ENCARVE_TAB_PICK=" & set "ENCARVE_TAB_ENV=" & set "ENCARVE_TAB_TITLE="

@echo off
setlocal

set "REGEXE=%SystemRoot%\System32\reg.exe"
set "HANDLER=%~dp0EnCarveTaskLink.cmd"

echo.
echo [EnCarve] Registering encarve:// protocol...
echo.
echo Handler:
echo   %HANDLER%
echo.

"%REGEXE%" add "HKCU\Software\Classes\encarve" ^
    /ve /t REG_SZ ^
    /d "URL:EnCarve Environment Protocol" /f >nul

"%REGEXE%" add "HKCU\Software\Classes\encarve" ^
    /v "URL Protocol" ^
    /t REG_SZ ^
    /d "" /f >nul

"%REGEXE%" add "HKCU\Software\Classes\encarve\DefaultIcon" ^
    /ve /t REG_SZ ^
    /d "\"%SystemRoot%\System32\cmd.exe\",0" /f >nul

"%REGEXE%" add "HKCU\Software\Classes\encarve\shell\open\command" ^
    /ve /t REG_SZ ^
    /d "\"%ComSpec%\" /d /c \"\"%HANDLER%\" \"%%1\"\"" /f >nul

if errorlevel 1 (
    echo.
    echo ERROR: Failed to register encarve://
    exit /b 1
)

echo.
echo [EnCarve] encarve:// protocol registered successfully.
echo.

endlocal
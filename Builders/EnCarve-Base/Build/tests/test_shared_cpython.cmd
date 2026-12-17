@echo off
setlocal EnableExtensions
set "TEST_DIR=%~dp0"
where powershell.exe >nul 2>nul || (echo [EnCarve][ERROR] Windows PowerShell is required for this test.& exit /b 2)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%TEST_DIR%test_shared_cpython.ps1"
exit /b %ERRORLEVEL%

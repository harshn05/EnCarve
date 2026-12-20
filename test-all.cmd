@echo off
rem ============================================================
rem  EnCarve - Run All Unit and Contract Tests
rem
rem  Place this file in the repository root and execute it.
rem
rem  Optional:
rem      set "PYTHON=C:\Path With Spaces\python.exe"
rem
rem  Requirements:
rem      Python 3.11+
rem      Windows PowerShell 5.1+
rem
rem  Test coverage:
rem      1. EnCarve-Base
rem      2. EnCarve-MSYS2
rem      3. EnCarve-Python
rem      4. EnCarve-ToolChains
rem      5. EnCarve-DotNet
rem      6. ThirdPartyNotices
rem      7. Documentation
rem      8. Orchestration
rem      9. Shared CPython contract (PowerShell)
rem     10. EnCarve-Base TLS tests
rem
rem  Exit codes:
rem      0 = All test groups passed
rem      1 = One or more groups failed or missing
rem ============================================================

setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1

set "PYTHON_ARGS="
set /a PASSED=0
set /a FAILED=0
set "FAILED_LIST="

echo.
echo ============================================================
echo  EnCarve - Full Test Suite
echo ============================================================
echo.

rem ------------------------------------------------------------
rem  1. Locate Python interpreter
rem ------------------------------------------------------------

if not defined PYTHON (
    for /f "delims=" %%P in ('where python 2^>nul') do (
        if not defined PYTHON set "PYTHON=%%P"
    )
)

if not defined PYTHON (
    where py >nul 2>&1
    if not errorlevel 1 (
        set "PYTHON=py"
        set "PYTHON_ARGS=-3"
    )
)

if not defined PYTHON (
    echo [ERROR] Python interpreter not found.
    echo Install Python 3.11+ or set PYTHON to python.exe.
    exit /b 1
)

echo Interpreter: %PYTHON% %PYTHON_ARGS%
echo.

rem ------------------------------------------------------------
rem  2. Validate Python version
rem ------------------------------------------------------------

"%PYTHON%" %PYTHON_ARGS% -c "import sys; print('Python version:', sys.version.split()[0]); sys.exit(0 if sys.version_info >= (3, 11) else 1)"

if errorlevel 1 (
    echo.
    echo [ERROR] Python 3.11 or newer is required.
    exit /b 1
)

echo.

rem ------------------------------------------------------------
rem  3. Configure Python test environment
rem ------------------------------------------------------------

set "PYTHONPATH=%CD%\Builders\EnCarve-Python\Build;%PYTHONPATH%"

rem ------------------------------------------------------------
rem  4. Define Python test suites
rem ------------------------------------------------------------

set "SUITES=Builders\EnCarve-Base\Build\tests Builders\EnCarve-MSYS2\Build\tests Builders\EnCarve-Python\Build\tests Builders\EnCarve-ToolChains\Build\tests Builders\EnCarve-DotNet\Build\tests ThirdPartyNotices\tests Tests\Documentation Tests\Orchestration"

rem ------------------------------------------------------------
rem  5. Execute Python unittest suites
rem ------------------------------------------------------------

for %%S in (%SUITES%) do (
    call :RunPythonSuite "%%~S"
)

rem ------------------------------------------------------------
rem  6. Execute Shared CPython PowerShell contract test
rem ------------------------------------------------------------

call :RunPowerShellTest "Builders\EnCarve-Base\Build\tests\test_shared_cpython.ps1"

rem ------------------------------------------------------------
rem  7. Execute dedicated TLS test runner
rem ------------------------------------------------------------

call :RunBatchTest "Builders\EnCarve-Base\Build\tests\Run-TLS-Tests.cmd"

rem ------------------------------------------------------------
rem  8. Final summary
rem ------------------------------------------------------------

echo.
echo ============================================================
echo  FINAL SUMMARY
echo ============================================================
echo.
echo  Passed groups : %PASSED%
echo  Failed groups : %FAILED%

if not "%FAILED_LIST%"=="" (
    echo.
    echo  Failed or missing groups:
    echo  %FAILED_LIST%
)

echo.
echo  Note:
echo  Unit and contract tests do not replace full Windows builds,
echo  integration tests, packaging, or runtime validation.
echo ============================================================

if %FAILED% GTR 0 (
    echo.
    echo [FAILED] One or more test groups failed.
    exit /b 1
)

echo.
echo [SUCCESS] All test groups passed.
exit /b 0


rem ============================================================
rem  Subroutine: Run Python unittest suite
rem ============================================================

:RunPythonSuite

echo.
echo ============================================================
echo  Running Python suite: %~1
echo ============================================================

if not exist "%~1\" (
    echo [MISSING] Test directory not found.
    set /a FAILED+=1
    set "FAILED_LIST=%FAILED_LIST% %~1 (missing)"
    exit /b 0
)

set "TEST_LOG=%TEMP%\EnCarve-Test-%RANDOM%-%RANDOM%.log"

"%PYTHON%" %PYTHON_ARGS% -m unittest discover -s "%~1" -p "test*.py" -v > "%TEST_LOG%" 2>&1

set "TEST_RC=%ERRORLEVEL%"

if exist "%TEST_LOG%" (
    type "%TEST_LOG%"
) else (
    echo [ERROR] Test log could not be created.
    set "TEST_RC=1"
)

if not "%TEST_RC%"=="0" (
    echo [FAILED] %~1
    set /a FAILED+=1
    set "FAILED_LIST=%FAILED_LIST% %~1"
) else (
    findstr /c:"Ran 0 tests" "%TEST_LOG%" >nul

    if not errorlevel 1 (
        echo [FAILED] No tests discovered.
        set /a FAILED+=1
        set "FAILED_LIST=%FAILED_LIST% %~1 (zero tests)"
    ) else (
        echo [PASSED] %~1
        set /a PASSED+=1
    )
)

if exist "%TEST_LOG%" del /q "%TEST_LOG%" >nul 2>&1

exit /b 0


rem ============================================================
rem  Subroutine: Run PowerShell contract test
rem ============================================================

:RunPowerShellTest

echo.
echo ============================================================
echo  Running PowerShell contract test: %~1
echo ============================================================

if not exist "%~1" (
    echo [MISSING] PowerShell test file not found.
    set /a FAILED+=1
    set "FAILED_LIST=%FAILED_LIST% %~1 (missing)"
    exit /b 0
)

where powershell.exe >nul 2>&1

if errorlevel 1 (
    echo [ERROR] Windows PowerShell is not available.
    set /a FAILED+=1
    set "FAILED_LIST=%FAILED_LIST% %~1 (PowerShell unavailable)"
    exit /b 0
)

powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~1"

if errorlevel 1 (
    echo [FAILED] %~1
    set /a FAILED+=1
    set "FAILED_LIST=%FAILED_LIST% %~1"
) else (
    echo [PASSED] %~1
    set /a PASSED+=1
)

exit /b 0


rem ============================================================
rem  Subroutine: Run CMD test runner
rem ============================================================

:RunBatchTest

echo.
echo ============================================================
echo  Running CMD test runner: %~1
echo ============================================================

if not exist "%~1" (
    echo [MISSING] CMD test runner not found.
    set /a FAILED+=1
    set "FAILED_LIST=%FAILED_LIST% %~1 (missing)"
    exit /b 0
)

call "%~1"
set "TEST_RC=%ERRORLEVEL%"

if not "%TEST_RC%"=="0" (
    echo [FAILED] %~1
    set /a FAILED+=1
    set "FAILED_LIST=%FAILED_LIST% %~1"
) else (
    echo [PASSED] %~1
    set /a PASSED+=1
)

exit /b 0

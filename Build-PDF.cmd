@echo off
setlocal
cd /d "%~dp0"

echo.
echo ==========================================
echo       EnCarve Documentation PDF
echo ==========================================
echo.

rem Remove the obsolete CSS file from the earlier browser-injected header approach.
if exist "tools\docs\pdf-build-header.css" del /q "tools\docs\pdf-build-header.css"

echo [1/7] Installing documentation dependencies...
python -m pip install -r requirements-docs.txt
if errorlevel 1 goto :error

python -m pip install -r requirements-docs-pdf.txt
if errorlevel 1 goto :error

echo.
echo [2/7] Running documentation regression tests...
call Tests\Documentation\Run-Tests.cmd
if errorlevel 1 goto :error

echo.
echo [3/7] Ensuring Playwright Chromium is installed...
python -m playwright install chromium
if errorlevel 1 goto :error

echo.
echo [4/7] Staging documentation...
python tools/docs/build_docs.py
if errorlevel 1 goto :error

python tools/docs/prepare_pdf_content.py --docs-root docs
if errorlevel 1 goto :error

if not exist "docs\stylesheets" mkdir "docs\stylesheets"
copy /y "tools\docs\site.css" "docs\stylesheets\site.css" >nul
if errorlevel 1 goto :error

python tools/docs/generate_pdf_timestamp.py
if errorlevel 1 goto :error

echo.
echo [5/7] Generating consolidated PDF...
set "MKDOCS_EXPORTER_PDF=true"
if exist "mkdocs.generated.yml" (
    python -m mkdocs build --strict --config-file mkdocs.generated.yml
) else (
    python -m mkdocs build --strict
)
if errorlevel 1 goto :error

if not exist "site\pdf\EnCarve-Documentation.pdf" goto :missing

echo.
echo [6/7] Adding centered clickable source-commit header...
python tools/docs/add_pdf_commit_header.py --pdf site/pdf/EnCarve-Documentation.pdf
if errorlevel 1 goto :error

python tools/docs/add_pdf_header_logo.py --pdf site/pdf/EnCarve-Documentation.pdf
if errorlevel 1 goto :error

python tools/docs/fix_pdf_cover_documentation_link.py --pdf site/pdf/EnCarve-Documentation.pdf
if errorlevel 1 goto :error

echo.
echo [7/7] Validating PDF text, layout and hyperlinks...
python tools/docs/validate_pdf_layout.py --pdf site/pdf/EnCarve-Documentation.pdf
if errorlevel 1 goto :error

echo.
echo ==========================================
echo SUCCESS: PDF generated and validated.
echo ==========================================
echo.
echo Output:
echo site\pdf\EnCarve-Documentation.pdf
echo.
exit /b 0

:missing
echo.
echo ERROR: PDF build completed but expected output was not found:
echo site\pdf\EnCarve-Documentation.pdf
echo.
exit /b 1

:error
echo.
echo ERROR: Documentation PDF generation failed.
echo.
exit /b 1

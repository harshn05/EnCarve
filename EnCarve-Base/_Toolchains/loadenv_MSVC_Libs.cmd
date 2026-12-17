@echo off

rem ============================================================
rem EnCarve - MSVC Libraries Environment
rem ============================================================

echo.
echo ------------------------------------------------------------
echo  EnCarve :: MSVC Libraries
echo ------------------------------------------------------------

if not defined ENCARVE_LIBS (
    echo [EnCarve] ENCARVE_LIBS is not defined.
    echo [EnCarve] No MSVC libraries loaded.
    exit /b 0
)

if not exist "%ENCARVE_LIBS%\msvc" (
    echo [EnCarve] MSVC library directory not found:
    echo          %ENCARVE_LIBS%\msvc
    exit /b 0
)

set "ENCARVE_MSVC_LIBS=%ENCARVE_LIBS%\msvc"

echo [EnCarve] MSVC libraries: %ENCARVE_MSVC_LIBS%

rem ============================================================
rem Qt
rem ============================================================

set "QT_ROOT=%ENCARVE_MSVC_LIBS%\qtbase\6.8.4"

if exist "%QT_ROOT%" (
    set "PATH=%QT_ROOT%\bin;%PATH%"
    set "CMAKE_PREFIX_PATH=%QT_ROOT%;%CMAKE_PREFIX_PATH%"
	set "INCLUDE=%QT_ROOT%\include;%INCLUDE%"
    set "LIB=%QT_ROOT%\lib;%LIB%"

    echo [EnCarve] Qt 6.8.4       : enabled
) else (
    echo [EnCarve] Qt 6.8.4       : not found
)



rem ============================================================
rem Armadillo
rem ============================================================

set "ARMADILLO_ROOT=%ENCARVE_MSVC_LIBS%\armadillo\15.4.2"

if exist "%ARMADILLO_ROOT%" (
    set "PATH=%ARMADILLO_ROOT%\bin;%PATH%"
    set "CMAKE_PREFIX_PATH=%ARMADILLO_ROOT%;%CMAKE_PREFIX_PATH%"
    set "INCLUDE=%ARMADILLO_ROOT%\include;%INCLUDE%"
    set "LIB=%ARMADILLO_ROOT%\lib;%LIB%"

    echo [EnCarve] Armadillo 15.4.2  : enabled
) else (
    echo [EnCarve] Armadillo 15.4.2  : not found
)



rem ============================================================
rem Common Libraries
rem ============================================================

call "%ConEmuBaseDir%\_Toolchains\loadenv_Common_Libs.cmd"


rem ============================================================
rem Future libraries
rem ============================================================
rem
rem VTK
rem ----
rem set "VTK_ROOT=%ENCARVE_MSVC_LIBS%\vtk\..."
rem
rem ITK
rem ----
rem set "ITK_ROOT=%ENCARVE_MSVC_LIBS%\itk\..."
rem
rem OpenCV
rem ------
rem set "OpenCV_ROOT=%ENCARVE_MSVC_LIBS%\opencv\..."
rem

echo.
echo [EnCarve] MSVC library environment initialized.
echo.





echo [EnCarve] INCLUDE=%INCLUDE%
echo [EnCarve] LIB=%LIB%
echo.
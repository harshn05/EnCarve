@echo off

rem ============================================================
rem EnCarve - MinGW Libraries Environment
rem ============================================================

echo.
echo ------------------------------------------------------------
echo  EnCarve :: MinGW Libraries
echo ------------------------------------------------------------


rem ============================================================
rem Validate EnCarveLibs
rem ============================================================

if not defined ENCARVE_LIBS (
    echo [EnCarve] ENCARVE_LIBS is not defined.
    echo [EnCarve] No MinGW libraries loaded.
    exit /b 0
)

if not exist "%ENCARVE_LIBS%\mingw" (
    echo [EnCarve] MinGW library directory not found:
    echo          %ENCARVE_LIBS%\mingw
    exit /b 0
)


set "ENCARVE_MINGW_LIBS=%ENCARVE_LIBS%\mingw"

echo [EnCarve] MinGW libraries: %ENCARVE_MINGW_LIBS%


rem ============================================================
rem Qt
rem ============================================================

set "QT_ROOT=%ENCARVE_MINGW_LIBS%\qtbase\6.8.4"

if exist "%QT_ROOT%" (
    set "PATH=%QT_ROOT%\bin;%PATH%"
    set "CMAKE_PREFIX_PATH=%QT_ROOT%;%CMAKE_PREFIX_PATH%"
	set "CPLUS_INCLUDE_PATH=%QT_ROOT%\include;%CPLUS_INCLUDE_PATH%"
	set "LIBRARY_PATH=%QT_ROOT%\lib;%LIBRARY_PATH%"



    echo [EnCarve] Qt 6.8.4       : enabled
) else (
    echo [EnCarve] Qt 6.8.4       : not found
)


rem ============================================================
rem VTK
rem ============================================================

set "VTK_ROOT=%ENCARVE_MINGW_LIBS%\vtk\9.4.2"

if exist "%VTK_ROOT%" (
    set "PATH=%VTK_ROOT%\bin;%PATH%"
    set "CMAKE_PREFIX_PATH=%VTK_ROOT%;%CMAKE_PREFIX_PATH%"
	set "CPLUS_INCLUDE_PATH=%VTK_ROOT%\include;%CPLUS_INCLUDE_PATH%"
    set "LIBRARY_PATH=%VTK_ROOT%\lib;%LIBRARY_PATH%"

    echo [EnCarve] VTK 9.4.2       : enabled
) else (
    echo [EnCarve] VTK 9.4.2       : not found
)





rem ============================================================
rem Armadillo
rem ============================================================

set "ARMADILLO_ROOT=%ENCARVE_MINGW_LIBS%\armadillo\15.4.2"

if exist "%ARMADILLO_ROOT%" (
    set "PATH=%ARMADILLO_ROOT%\bin;%PATH%"
    set "CMAKE_PREFIX_PATH=%ARMADILLO_ROOT%;%CMAKE_PREFIX_PATH%"
    set "CPLUS_INCLUDE_PATH=%ARMADILLO_ROOT%\include;%CPLUS_INCLUDE_PATH%"
    set "LIBRARY_PATH=%ARMADILLO_ROOT%\lib;%LIBRARY_PATH%"

    echo [EnCarve] Armadillo 15.4.2  : enabled
) else (
    echo [EnCarve] Armadillo 15.4.2  : not found
)



rem ============================================================
rem Common Libraries
rem ============================================================

call "%ConEmuBaseDir%\_Toolchains\loadenv_Common_Libs.cmd"

echo [EnCarve] CPLUS_INCLUDE_PATH=%CPLUS_INCLUDE_PATH%
echo [EnCarve] LIBRARY_PATH=%LIBRARY_PATH%
echo.


echo.
echo [EnCarve] MinGW library environment initialized.
echo.






@echo off
REM USFM to SRT Converter - Build EXE Script for Windows

echo.
echo ============================================
echo   USFM to SRT Converter - Build EXE
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://www.python.org/
    pause
    exit /b 1
)

echo Python found!
python --version
echo.

REM Extract version from usfm_to_srt.py
echo Extracting version...
for /f "tokens=2 delims==" %%i in ('findstr /C:"VERSION = " usfm_to_srt.py') do set VERSION_LINE=%%i
for /f "tokens=* delims= " %%a in ("%VERSION_LINE%") do set VERSION_LINE=%%a
set VERSION=%VERSION_LINE:"=%
echo Version: %VERSION%
echo.

echo [1/4] Installing PyInstaller...
echo.
pip install pyinstaller
if errorlevel 1 (
    echo ERROR: Failed to install PyInstaller
    pause
    exit /b 1
)

echo.
echo [2/4] Testing the converter...
echo.
python test_srt_converter.py
if errorlevel 1 (
    echo ERROR: Test failed
    pause
    exit /b 1
)

echo.
echo [3/4] Building standalone EXE...
echo This may take 1-2 minutes...
echo.
pyinstaller --onefile --name usfm-to-srt-v%VERSION% --console usfm_to_srt.py
if errorlevel 1 (
    echo ERROR: Build failed
    pause
    exit /b 1
)

echo.
echo [4/4] Verifying EXE...
if exist "dist\usfm-to-srt-v%VERSION%.exe" (
    echo.
    echo SUCCESS! EXE created at: dist\usfm-to-srt-v%VERSION%.exe
    
    REM Get file size
    for %%A in ("dist\usfm-to-srt-v%VERSION%.exe") do (
        set size=%%~zA
        set /a sizeInMB=%%~zA/1024/1024
    )
    echo File size: ~!sizeInMB!MB
    
    echo.
    echo Testing EXE with sample files...
    if exist "42MRKsnd.SFM" if exist "C01-01-MRK-01-timing.txt" (
        dist\usfm-to-srt-v%VERSION%.exe 42MRKsnd.SFM C01-01-MRK-01-timing.txt test-output.srt
        if errorlevel 1 (
            echo WARNING: EXE test failed
        ) else (
            echo EXE test passed!
            if exist "test-output.srt" (
                del test-output.srt
            )
        )
    ) else (
        echo Skipping EXE test - sample files not found
    )
    
    echo.
    echo ============================================
    echo   BUILD COMPLETED SUCCESSFULLY!
    echo ============================================
    echo.
    echo Your standalone EXE is ready:
    echo   dist\usfm-to-srt-v%VERSION%.exe
    echo.
    echo Usage:
    echo   dist\usfm-to-srt-v%VERSION%.exe [USFM_FILE] [TIMING_FILE] [OUTPUT_FILE]
    echo.
    echo Example:
    echo   dist\usfm-to-srt-v%VERSION%.exe 42MRKsnd.SFM C01-01-MRK-01-timing.txt output.srt
    echo.
    echo You can now:
    echo   1. Copy it to any Windows machine (no Python needed^)
    echo   2. Distribute it to your users
    echo   3. Integrate it with your C# application
    echo.
) else (
    echo ERROR: EXE was not created
    pause
    exit /b 1
)

pause

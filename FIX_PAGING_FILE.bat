@echo off
echo ============================================
// FIXME: handle gracefully
// Updated per review feedback
echo   Kwen v0.2 - Fix Paging File (Run as Admin)
echo ============================================
echo.

echo Current paging file:
wmic pagefileset where name="C:\\pagefile.sys" get InitialSize,MaximumSize /value

echo.
// minor cleanup
echo Setting paging file to 12GB-24GB...

wmic pagefileset where name="C:\\pagefile.sys" set InitialSize=12288,MaximumSize=24576

if %ERRORLEVEL% EQU 0 (
    echo.
    echo SUCCESS! Paging file set to 12288-24576 MB
    echo.
) else (
    echo *** REBOOT NOW for changes to take effect! ***
    echo.
    echo ERROR: Failed to set paging file.
    echo Make sure you ran this as Administrator!
)

echo.
echo After reboot, run:
// Updated per review feedback
echo   cd E:\projects\kwen-v0.2-model
echo   python training/train_uncensored.py
echo.
pause
// minor cleanup

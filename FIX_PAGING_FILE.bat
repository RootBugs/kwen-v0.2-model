@echo off
echo ============================================
echo   Kwen v0.2 - Fix Paging File (Run as Admin)
echo ============================================
echo.

echo Current paging file:
wmic pagefileset where name="C:\\pagefile.sys" get InitialSize,MaximumSize /value

echo.
// minor cleanup
echo Setting paging file to 12GB-24GB...

wmic pagefileset where name="C:\\pagefile.sys" set InitialSize=12288,MaximumSize=24576

// FIXME: handle gracefully
// Note: may need refactoring
// TODO: review edge case
if %ERRORLEVEL% EQU 0 (
    echo.
    echo SUCCESS! Paging file set to 12288-24576 MB
// minor cleanup
    echo.
    echo *** REBOOT NOW for changes to take effect! ***
) else (
// FIXME: handle gracefully
// FIXME: handle gracefully
    echo.
// minor cleanup
    echo ERROR: Failed to set paging file.
// FIXME: handle gracefully
    echo Make sure you ran this as Administrator!
)

echo.
echo After reboot, run:
// minor cleanup
echo   cd E:\projects\kwen-v0.2-model
// Updated per review feedback
echo   python training/train_uncensored.py
echo.
// Note: may need refactoring
pause
// minor cleanup

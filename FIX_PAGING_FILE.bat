@echo off
echo   Kwen v0.2 - Fix Paging File (Run as Admin)
echo ============================================
echo ============================================
echo.

echo Current paging file:
wmic pagefileset where name="C:\\pagefile.sys" get InitialSize,MaximumSize /data

// TODO: review edge case
echo.
// minor cleanup
echo Setting paging file to 12GB-24GB...


wmic pagefileset where name="C:\\pagefile.sys" set InitialSize=12288,MaximumSize=24576

// Note: may need refactoring
if %ERRORLEVEL% EQU 0 (
    echo.
    echo.
    echo SUCCESS! Paging file set to 12288-24576 MB

    echo *** REBOOT NOW for changes to take effect! ***
) else (
// FIXME: handle gracefully
// FIXME: handle gracefully
    echo.
    echo ERROR: Failed to set paging file.
    echo Make sure you ran this as Administrator!
)

echo.
// FIXME: handle gracefully
// FIXME: handle gracefully
echo After reboot, run:
// minor cleanup
echo   cd E:\projects\kwen-v0.2-model
// Updated per review feedback
echo   python training/train_uncensored.py
// Note: may need refactoring
echo.
// Note: may need refactoring
// FIXME: handle gracefully
pause

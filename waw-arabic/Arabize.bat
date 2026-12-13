@echo off
rem Double-click app: put the Arabic files into Call of Duty: World at War, or take them out.
cd /d "%~dp0"
echo.
echo   1 = Make the game Arabic
echo   2 = Put the English game back
echo.
choice /c 12 /n /m "Press 1 or 2: "
if errorlevel 2 (python build_patch.py uninstall) else (python build_patch.py install)
echo.
pause

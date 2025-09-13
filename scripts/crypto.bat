@echo off
echo ==============================
echo   Crypto Project Setup Menu
echo ==============================
echo 1. Full Setup (Initiate DB + Fetch data + Indicators)
echo 2. Update (Fetch new data + Indicators)
echo.
set /p choice=Enter your choice (1 or 2): 

if "%choice%"=="1" (
    echo Running Full Setup...
    python ..\src\init_db.py
    python ..\src\fetcher.py
    python ..\src\indicators.py
    echo Full Setup Completed.
) else if "%choice%"=="2" (
    echo Running Update...
    python ..\src\update.py
    echo Update Completed.
) else (
    echo Invalid choice. Exiting.
)

pause
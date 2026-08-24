@echo off
REM run.bat — one double-click to launch Chokepoint. No commands to remember.
REM Claude Code: keep this file working at every milestone. If launching
REM changes, this file changes with it.

cd /d "%~dp0"

REM This project's dedicated port. MUST match PORT in verify.py
REM (guarded by tests/test_invariants.py).
set PORT=5087

REM Activate the virtual environment if there is one.
if exist ".venv\Scripts\activate.bat" call ".venv\Scripts\activate.bat"

if not exist "app.py" (
    echo Nothing to run yet: app.py arrives at milestone M4.
    echo Until then, the world runs headless from the terminal:
    echo     python -m engine.solve                     ^<-- the baseline world
    echo     python -m engine.shock scenarios\suez_closed.json
    pause
    exit /b 0
)

echo Starting Chokepoint... when you see it's running, open http://127.0.0.1:%PORT%/
start "" http://127.0.0.1:%PORT%/
REM ---- EDIT THIS ONE LINE PER PROJECT ----
python app.py
REM -----------------------------------------

REM Keep the window open if the app crashes, so the error is readable.
echo.
echo The app has stopped. If there is an error above, screenshot or copy it.
pause

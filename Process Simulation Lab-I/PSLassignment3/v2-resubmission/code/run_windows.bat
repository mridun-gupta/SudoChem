@echo off
REM ENERGY-025 CSP Thermal Storage - Windows launcher. Double-click this file.
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py -3 pre_run.py %*) else (python pre_run.py %*)
if errorlevel 1 pause

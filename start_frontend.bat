@echo off
echo === DriveLegal Frontend ===
cd /d "%~dp0frontend"
echo Installing npm packages...
npm install
echo.
echo Starting React dev server at http://localhost:5173
echo.
npm run dev
pause

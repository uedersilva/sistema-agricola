@echo off
echo === INICIANDO SISTEMA AGRÍCOLA ===
echo.

echo 1. Iniciando Backend (Flask)...
start cmd /k "cd backend && venv\Scripts\activate && python app.py"
timeout /t 5

echo.
echo 2. Iniciando Frontend (React)...
start cmd /k "cd frontend && npm start"
timeout /t 10

echo.
echo 3. Abrindo navegador...
start http://localhost:3000

echo.
echo Sistema iniciado com sucesso!
echo Backend: http://localhost:5000
echo Frontend: http://localhost:3000
pause
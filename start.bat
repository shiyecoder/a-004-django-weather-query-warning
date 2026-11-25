@echo off
echo Starting Weather System...
echo.

echo Starting Django backend...
cd backend
start "Django Backend" cmd /k "python manage.py runserver"
cd ..

timeout /t 3 /nobreak >nul

echo Starting Vue frontend...
cd frontend
start "Vue Frontend" cmd /k "npm run dev"
cd ..

echo.
echo Both servers are starting...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
pause








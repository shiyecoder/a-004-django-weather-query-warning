#!/bin/bash

echo "Starting Weather System..."
echo ""

echo "Starting Django backend..."
cd backend
python manage.py runserver &
BACKEND_PID=$!
cd ..

sleep 3

echo "Starting Vue frontend..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "Both servers are starting..."
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:5173"
echo ""
echo "Press Ctrl+C to stop all servers"

# Wait for user interrupt
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT TERM
wait








@echo off
title ContractCommand - Defense Procurement System
cd /d "%~dp0"
echo ======================================================================
echo  ContractCommand -- Defense Contract ^& Procurement System
echo ======================================================================
echo.
echo  Local URL: http://127.0.0.1:8000/login/
echo  Universal Password: DefenseSecure2026!
echo  Demo Users: proc_mgr ^| contract_mgr ^| finance_off ^| auditor ^| admin
echo.
echo ======================================================================
echo.
.\venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
pause

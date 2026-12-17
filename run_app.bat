@echo off
echo Avvio Mazinga 3000 con Python Launcher (py)...
echo.

REM Questo script usa "py" per essere compatibile con installazioni
REM Python senza permessi admin e PATH non perfetti.

py app.py

if errorlevel 1 (
    echo.
    echo [ERRORE] Impossibile avviare l'applicazione.
    echo Prova manualmente: py app.py
    echo Oppure installa le dipendenze con: py -m pip install -r requirements.txt
    pause
)
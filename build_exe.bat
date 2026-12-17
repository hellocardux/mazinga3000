@echo off
setlocal

echo ================================================
for /f "delims=" %%V in ('py -c "from version_info import APP_VERSION; print(APP_VERSION)"') do set APP_VERSION=%%V

echo   Mazinga 3000 %APP_VERSION% - Build EXE (PyInstaller)
echo ================================================
echo.

REM Usa "py" (Python Launcher) e "py -m pip" per ambienti senza admin / PATH problematico

REM Check if PyInstaller is installed (using the correct Python)
py -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo [INFO] PyInstaller non trovato. Installazione in corso con py -m pip...
    py -m pip install pyinstaller
    if errorlevel 1 (
        echo [ERRORE] Impossibile installare PyInstaller.
        echo Prova manualmente: py -m pip install pyinstaller
        pause
        exit /b 1
    )
)

echo [INFO] Avvio build con PyInstaller...
echo.

REM --onefile     = singolo eseguibile
REM --windowed    = nessuna console (app GUI)
REM --add-data    = include il file di mapping (ReportOpsEngine.xlsx)
REM --name        = nome dell'eseguibile
REM --clean       = pulisce cache prima della build

py -m PyInstaller ^
    --onefile ^
    --windowed ^
    --clean ^
    --add-data "ReportOpsEngine.xlsx;." ^
    --name "Mazinga3000" ^
    app.py

if errorlevel 1 (
    echo.
    echo [ERRORE] Build fallita.
    pause
    exit /b 1
)

echo.
echo ================================================
echo   Build completata con successo!
echo ================================================
echo.
echo L'eseguibile si trova in:
echo   dist\Mazinga3000.exe
echo.
echo IMPORTANTE:
echo - Copia il file "Mazinga3000_Documentazione.html" accanto all'exe se vuoi distribuirlo.
echo - L'exe cerchera' automaticamente ReportOpsEngine.xlsx nella stessa cartella.
echo - Puoi mettere i tuoi report mensili nella stessa cartella dell'exe per l'auto-discovery.
echo.
echo Per lanciare l'app senza exe:   py app.py
echo Per installare dipendenze:      py -m pip install -r requirements.txt
echo.

pause

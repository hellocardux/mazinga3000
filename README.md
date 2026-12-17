# Mazinga 3000

Applicazione desktop per i report Maserati Academy: import del Training Gap, Class Planner e Role Analytics.

## Avvio

```bat
py -m pip install -r requirements.txt
py app.py
```

Oppure `run_app.bat`.

## File locali non inclusi

Il repository contiene solo il codice. Restano sulla macchina:

- i report Excel mensili
- `ReportOpsEngine.xlsx` (mapping lingue ed email), nella stessa cartella dell'app o selezionato dall'interfaccia
- `mazinga_config.json`, creato al primo salvataggio del percorso di mapping

Per l'eseguibile: `build_exe.bat` (richiede `ReportOpsEngine.xlsx` nella cartella di build).

# Mazinga 3000 Next — Training Intelligence

Versione 3.0.0 · Maserati Academy

Applicazione Windows per analisi dei training gap, pianificazione delle classi e analisi della rete dealer. Ideazione, sviluppo e supporto: Massimo Cardolicchio (massimo.cardolicchio@maserati.com).

## Utilizzo
Estrarre l'intera distribuzione Windows e avviare `Mazinga3000Next.exe`. Conservare `_internal` accanto all'eseguibile. In Data Hub selezionare Training Gap Report e Reference Mapping (`ReportOpsEngine.xlsx`). I dati aziendali non sono inclusi nel repository.

## Sviluppo e build
Da root, su Windows con Python 64 bit:
```powershell
python -m venv .venv-next
.\.venv-next\Scripts\python.exe -m pip install -r mazinga_next\requirements-build.txt
.\.venv-next\Scripts\python.exe -m mazinga_next.main
.\mazinga_next\build_windows.bat
```
Output: `mazinga_next/dist-next/Mazinga3000Next`. Lo script esegue test e smoke test. Conservare il motore legacy `engine.py` e `excel_exporter.py`.

## Documentazione
- [Changelog](CHANGELOG.md)
- [Note di distribuzione](mazinga_next/RELEASE.md)
- [Guida tecnica](mazinga_next/README.md)

La versione 2.5 rimane nello storico Git. Le anomalie grafiche note sono documentate nelle note di distribuzione.

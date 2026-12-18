# Distribuzione Windows 3.0.0

Eseguire `mazinga_next/build_windows.bat` dalla root dopo aver creato `.venv-next`. Verificare che lo script termini con successo, avviare l'EXE e controllare import, export, cronologia e preferenze. Registrare `pip freeze` per riproducibilità. Comprimere l'intera cartella `dist-next/Mazinga3000Next`, incluso `_internal`, senza report aziendali, mapping, configurazioni o ambiente Python. Eseguibile non firmato: rispettare le policy endpoint aziendali.

Limitazioni note: UI-002 aloni e piccoli disallineamenti; UI-003 rendering software incompleto. Verificare la compatibilità grafica sui PC destinatari. Nessuna nuova verifica Figma indipendente. La beta è stata collaudata dall'utente; la build 3.0.0 deve ancora essere verificata prima del merge e del tag.

Supporto: Massimo Cardolicchio — massimo.cardolicchio@maserati.com.

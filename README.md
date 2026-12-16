# Miliboard

Soundboard PWA per telefono: quattro risate da sit-com, applausi e "Uooo".

- Sito statico, nessuna build: basta servire la cartella via HTTPS (es. GitHub Pages).
- Dopo la prima apertura funziona offline e si può installare ("Aggiungi a schermata Home").
- Tocca un bottone per far partire il suono, toccalo di nuovo per fermarlo.

## Suoni

I file in `sounds/` sono generati per sintesi da `tools/genera_suoni.py`
(richiede `numpy`, `scipy`, `ffmpeg`). Per usare registrazioni vere basta
sostituire gli mp3 mantenendo gli stessi nomi.

Dopo ogni modifica a file o suoni, aumenta `CACHE` in `sw.js`
(`miliboard-v1` → `v2`…) così i telefoni scaricano la versione nuova.

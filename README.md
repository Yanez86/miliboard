# Miliboard

Soundboard PWA per telefono: quattro risate da sit-com, applausi e "Uooo".

- Sito statico, nessuna build: basta servire la cartella via HTTPS (es. GitHub Pages).
- Dopo la prima apertura funziona offline e si può installare ("Aggiungi a schermata Home").
- Tocca un bottone per far partire il suono, toccalo di nuovo per fermarlo.
- Il bottone "Libidine" non ha un suono incluso: al primo tocco chiede un file audio dal
  telefono, che resta salvato solo su quel dispositivo. Tienilo premuto per cambiarlo.

## Loop station

`loop.html` (si apre dal tasto in alto a destra) ha dodici pulsanti colorati: ognuno accende
un giro techno di due battute, tutti a tempo fra loro, con velocità regolabile. Con il selettore
in basso su "Colpo" ogni tocco suona invece una volta sola. I suoni sono
sintetizzati dal telefono con Web Audio, quindi non ci sono file audio da scaricare.

## Suoni

I file in `sounds/` sono registrazioni vere di pubblico, tutte in pubblico dominio (CC0):
l'elenco delle fonti è in `sounds/FONTI.md`. `tools/prepara_suoni.py` (richiede `ffmpeg`)
le riscarica, le taglia e le porta allo stesso volume. Per cambiare un suono basta
sostituire l'mp3 mantenendo lo stesso nome.

Dopo ogni modifica a file o suoni, aumenta `CACHE` in `sw.js`
(`miliboard-v1` → `v2`…) così i telefoni scaricano la versione nuova.

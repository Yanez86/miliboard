#!/usr/bin/env python3
"""Scarica da Freesound le registrazioni (tutte CC0) e prepara gli mp3 in sounds/.

Uso:  python3 tools/prepara_suoni.py [cartella-cache]   (richiede ffmpeg)
Le fonti sono elencate in sounds/FONTI.md.
"""
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
CACHE = Path(sys.argv[1]) if len(sys.argv) > 1 else RADICE / ".cache-suoni"
ANTEPRIME = "https://cdn.freesound.org/previews/{}/{}-hq.mp3"

# nome del file -> (anteprima Freesound, inizio in secondi, fine in secondi; None = tutto)
SUONI = {
    "risate": ("383207_2247456", 10.5, 14.8),           # 3ª risata di "Sitcom Laughter 9x"
    "risatina": ("383207_2247456", 40.6, 43.3),         # 9ª, breve e leggera
    "risatona": ("383207_2247456", 0.0, 7.1),           # 1ª, la più lunga e forte
    "risata-applausi": ("371562_2247456", None, None),  # "Sitcom Laughter with Applause"
    "applausi": ("334941_1708499", None, None),         # "Applause"
    "uooo": ("752706_9250976", None, None),             # "Voice_Crowd_Small_Expression_Awww"
}
VOLUME_MEDIO = -19.0  # dB, uguale per tutti i bottoni
GUADAGNO_MAX = 9.0    # dB, per non alzare troppo il fruscio dei suoni più deboli


def scarica(codice):
    CACHE.mkdir(exist_ok=True)
    dest = CACHE / f"{codice}.mp3"
    if not dest.exists():
        url = ANTEPRIME.format(codice.split("_")[0][:-3], codice)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 soundboard-fetch"})
        dest.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    return dest


def ffmpeg(*args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-y", *args], capture_output=True, text=True, check=True).stderr


for nome, (codice, inizio, fine) in SUONI.items():
    sorgente = scarica(codice)
    taglio = [] if inizio is None else ["-ss", str(inizio), "-to", str(fine)]
    # toglie il silenzio in testa e in coda (la coda rovesciando il suono)
    pulizia = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
               "silenceremove=start_periods=1:start_threshold=-50dB,areverse")
    grezzo = CACHE / f"{nome}.wav"
    ffmpeg(*taglio, "-i", str(sorgente), "-af", pulizia, "-ar", "44100", "-ac", "2", str(grezzo))
    misura = ffmpeg("-i", str(grezzo), "-af", "volumedetect", "-f", "null", "-")
    medio = float(re.search(r"mean_volume: ([-\d.]+)", misura).group(1))
    durata = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(grezzo)],
        capture_output=True, text=True, check=True).stdout)
    guadagno = min(VOLUME_MEDIO - medio, GUADAGNO_MAX)
    filtri = (f"volume={guadagno:.1f}dB,alimiter=limit=0.89:level=false,"
              f"afade=t=in:d=0.01,afade=t=out:st={durata - 0.12:.2f}:d=0.12")
    dest = RADICE / "sounds" / f"{nome}.mp3"
    ffmpeg("-i", str(grezzo), "-af", filtri, "-codec:a", "libmp3lame", "-q:a", "3", str(dest))
    print(f"{dest.name}: {durata:.1f}s, {dest.stat().st_size // 1024} kB (guadagno {guadagno:+.1f} dB)")

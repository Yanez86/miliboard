#!/usr/bin/env python3
"""Genera i tre suoni della soundboard per sintesi (nessun campione esterno).

Uso:  python3 tools/genera_suoni.py   (richiede numpy, scipy, ffmpeg)
Senza argomenti rigenera tutti i file in sounds/; con dei nomi solo quelli
(es. `risatina risatona`).
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, lfilter

SR = 44100
OUT = Path(__file__).resolve().parent.parent / "sounds"
rng = np.random.default_rng(1986)

# Formanti (Hz) e guadagni relativi delle vocali usate
VOCALI = {
    "a": ((750, 1250, 2600, 3400), (1.0, 0.6, 0.25, 0.1)),
    "e": ((500, 1800, 2550, 3400), (1.0, 0.5, 0.25, 0.1)),
    "u": ((320, 800, 2300, 3300), (1.0, 0.35, 0.08, 0.04)),
    "o": ((520, 900, 2450, 3300), (1.0, 0.5, 0.12, 0.05)),
}


def bandpass(x, f, q):
    lo, hi = f * (1 - 0.5 / q), f * (1 + 0.5 / q)
    b, a = butter(1, [lo / (SR / 2), min(hi / (SR / 2), 0.99)], btype="band")
    return lfilter(b, a, x)


def formanti(x, vocale, scala=1.0):
    freqs, gains = VOCALI[vocale]
    return sum(g * bandpass(x, f * scala, 6.0) for f, g in zip(freqs, gains))


def sorgente(f0, soffio=0.06):
    """Impulso glottale grezzo: dente di sega ammorbidito + un po' d'aria."""
    fase = np.cumsum(f0 / SR)
    saw = 2 * (fase % 1) - 1
    b, a = butter(1, 1800 / (SR / 2))
    return lfilter(b, a, saw) + soffio * rng.standard_normal(len(f0))


def pan(mono, p):
    """p in [-1, 1] -> stereo a potenza costante."""
    ang = (p + 1) * np.pi / 4
    return np.stack([mono * np.cos(ang), mono * np.sin(ang)], axis=1)


def riverbero(st, durata=0.5, mix=0.22):
    n = int(durata * SR)
    out = np.empty_like(st)
    for c in range(2):
        ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (durata * SR / 5))
        ir[: int(0.008 * SR)] = 0
        ir /= np.sqrt(np.sum(ir**2))
        out[:, c] = st[:, c] + mix * fftconvolve(st[:, c], ir)[: len(st)]
    return out


def voce_casuale():
    """f0 di base e scala dei formanti: metà uomini, metà donne."""
    if rng.random() < 0.5:
        return rng.uniform(105, 165), rng.uniform(0.92, 1.03)
    return rng.uniform(190, 290), rng.uniform(1.08, 1.22)


def risata_singola(n_tot, inizio, forza=(0.6, 1.0), tenuta=(0.5, 0.85), acuto=(1.25, 1.7)):
    f0_base, scala = voce_casuale()
    f0_base *= rng.uniform(*acuto)  # ridendo la voce sale
    vocale = rng.choice(["a", "a", "e"])
    f0 = np.zeros(n_tot)
    amp = np.zeros(n_tot)
    aria = np.zeros(n_tot)
    t = inizio
    tenuta_voce = tenuta
    forza = rng.uniform(*forza)
    while t < n_tot / SR - 0.4 and forza > 0.12:
        ritmo = rng.uniform(4.3, 6.0)
        n_sill = rng.integers(3, 9)
        for k in range(n_sill):
            i0 = int(t * SR)
            dur = int(rng.uniform(0.45, 0.6) / ritmo * SR)
            if i0 + dur >= n_tot:
                break
            calo = 1 - 0.07 * k
            env = np.hanning(dur) ** 0.7
            amp[i0 : i0 + dur] = env * forza * calo
            glide = np.linspace(1.06, 0.94, dur)
            f0[i0 : i0 + dur] = f0_base * (1 - 0.035 * k) * glide
            # la "h" aspirata prima di ogni sillaba
            h0 = max(i0 - int(0.04 * SR), 0)
            aria[h0:i0] += np.hanning(i0 - h0) * forza * calo * 0.5 if i0 > h0 else 0
            t += 1 / ritmo * rng.uniform(0.9, 1.12)
        t += rng.uniform(0.25, 0.7)  # ripresa di fiato
        forza *= rng.uniform(*tenuta_voce)
    f0[f0 == 0] = f0_base
    voce = formanti(sorgente(f0, 0.1) * amp, vocale, scala)
    fiato = formanti(rng.standard_normal(n_tot) * aria, vocale, scala) * 0.5
    return voce + fiato


def risate(durata=4.6, voci=70, piena=1.2, coda=1.5, sparpaglio=0.22, **voce):
    """Risata del pubblico: `piena` secondi a tutto volume, poi cala con costante `coda`."""
    n = int(durata * SR)
    mix = np.zeros((n, 2))
    for _ in range(voci):
        inizio = abs(rng.normal(0.05, sparpaglio))
        v = risata_singola(n, inizio, **voce) * rng.uniform(0.4, 1.0)
        mix += pan(v, rng.uniform(-0.85, 0.85))
    t = np.arange(n) / SR
    mix *= (np.minimum(t / 0.15, 1) * np.exp(-np.maximum(t - piena, 0) / coda))[:, None]
    return riverbero(mix)


def risatina():
    """Poche persone che ridacchiano, breve."""
    return risate(2.6, 16, piena=0.5, coda=0.6, sparpaglio=0.3,
                  forza=(0.35, 0.7), tenuta=(0.3, 0.6), acuto=(1.1, 1.4))


def risatona():
    """Tutto lo studio che non riesce a smettere."""
    return risate(8.0, 120, piena=3.2, coda=2.2, sparpaglio=0.35,
                  forza=(0.75, 1.0), tenuta=(0.75, 0.97), acuto=(1.35, 1.85))


def risata_applausi(durata=7.5):
    """La risata che si trasforma in applauso."""
    n = int(durata * SR)
    mix = np.zeros((n, 2))
    r = risate(5.0, 80, piena=1.6, coda=1.3)
    mix[: len(r)] += r / np.max(np.abs(r))
    ritardo = int(1.0 * SR)
    a = applausi(durata - 1.0, 110, attacco=1.4)
    mix[ritardo:] += 0.9 * a / np.max(np.abs(a))
    return mix


def uooo(durata=3.0, voci=60):
    n = int(durata * SR)
    mix = np.zeros((n, 2))
    for _ in range(voci):
        f0_base, scala = voce_casuale()
        if f0_base < 180 and rng.random() < 0.4:  # un po' più voci femminili
            f0_base, scala = rng.uniform(200, 290), rng.uniform(1.08, 1.22)
        i0 = int(abs(rng.normal(0.0, 0.16)) * SR)
        dur = min(int(rng.uniform(1.5, 2.3) * SR), n - i0)
        x = np.linspace(0, 1, dur)
        # intonazione: breve salita, poi discesa dolce (in semitoni)
        picco = rng.uniform(0.12, 0.25)
        semi = np.where(
            x < picco,
            rng.uniform(1.5, 3.5) * (x / picco - 1) + 5,
            5 - rng.uniform(5, 8) * (np.maximum(x - picco, 0) / (1 - picco)) ** 1.3,
        )
        vib = 0.25 * np.sin(2 * np.pi * rng.uniform(4.5, 6) * x * dur / SR + rng.uniform(0, 6))
        f0 = f0_base * 1.25 * 2 ** ((semi + vib * x) / 12)
        env = np.minimum(x / 0.08, 1) * np.minimum((1 - x) / 0.45, 1) ** 1.5
        src = sorgente(f0, 0.05) * env
        # da "u" a "o": dissolvenza incrociata fra le due vocali
        w = np.clip((x - 0.05) / rng.uniform(0.2, 0.4), 0, 1)
        v = (1 - w) * formanti(src, "u", scala) + w * formanti(src, "o", scala)
        seg = np.zeros(n)
        seg[i0 : i0 + dur] = v * rng.uniform(0.4, 1.0)
        mix += pan(seg, rng.uniform(-0.85, 0.85))
    return riverbero(mix, 0.6, 0.28)


def applausi(durata=6.0, persone=110, attacco=0.3):
    n = int(durata * SR)
    mix = np.zeros((n, 2))
    for _ in range(persone):
        ritmo = rng.uniform(3.2, 5.2)
        t = abs(rng.normal(0.0, 0.25 + max(attacco - 0.3, 0) / 2))
        fine = durata - abs(rng.normal(0.6, 0.9))
        imp = np.zeros(n)
        while t < min(fine, durata - 0.05):
            imp[int(t * SR)] = rng.uniform(0.6, 1.0)
            t += 1 / ritmo * rng.uniform(0.88, 1.14)
        env = lfilter([1], [1, -np.exp(-1 / (rng.uniform(0.004, 0.012) * SR))], imp)
        colpo = bandpass(rng.standard_normal(n) * env, rng.uniform(900, 2800), rng.uniform(1.2, 3))
        mix += pan(colpo * rng.uniform(0.3, 1.0), rng.uniform(-0.95, 0.95))
    t = np.arange(n) / SR
    mix *= (np.minimum(t / attacco, 1) ** 0.5 * np.minimum((durata - t) / 1.6, 1) ** 1.5)[:, None]
    return riverbero(mix, 0.7, 0.3)


def salva(nome, st):
    st = st / np.max(np.abs(st)) * 0.92
    fade = int(0.03 * SR)
    st[-fade:] *= np.linspace(1, 0, fade)[:, None]
    pcm = (st * 32767).astype("<i2").tobytes()
    OUT.mkdir(exist_ok=True)
    dest = OUT / f"{nome}.mp3"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2",
         "-i", "-", "-codec:a", "libmp3lame", "-q:a", "4", str(dest)],
        input=pcm, check=True,
    )
    print(f"{dest.name}: {len(st) / SR:.1f}s, {dest.stat().st_size // 1024} kB")


if __name__ == "__main__":
    suoni = {"risate": risate, "risatina": risatina, "risatona": risatona,
             "risata-applausi": risata_applausi, "applausi": applausi, "uooo": uooo}
    for nome in sys.argv[1:] or suoni:
        salva(nome, suoni[nome]())

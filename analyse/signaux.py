import argparse
import re
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

BASE = Path(__file__).resolve().parent
ACQUISITIONS = BASE.parent / "acquisition/server-computer"
DEFAUT = ACQUISITIONS / "phase-1/uploads-1min20-normal"


def arguments(mode):
    parser = argparse.ArgumentParser(description=f"Export des images pour {mode}")
    parser.add_argument("source", nargs="?", type=Path, default=DEFAUT,
                        help="Dossier contenant les WAV ou fichier WAV")
    parser.add_argument("--limite", type=int, help="Nombre de WAV à traiter")
    parser.add_argument("--sortie", type=Path, help="Dossier de destination")
    args = parser.parse_args()
    source = args.source.resolve()
    if source.is_file() and source.suffix.lower() == ".wav":
        fichiers = [source]
        dossier = source.parent
    else:
        dossier = source
        fichiers = sorted(source.glob("*.[wW][aA][vV]"),
                          key=lambda p: [int(s) if s.isdigit() else s
                                         for s in re.split(r"(\d+)", p.name)])
    if not fichiers:
        parser.error(f"Aucun WAV dans {source}")
    if args.limite is not None and args.limite < 1:
        parser.error("--limite doit être positive")
    fichiers = fichiers[:args.limite]
    groupe = dossier.relative_to(ACQUISITIONS) if dossier.is_relative_to(ACQUISITIONS) else Path(dossier.name)
    if mode == "ia":
        if args.sortie:
            return fichiers, args.sortie / "PNG", args.sortie / "NPZ"
        dossier_ia = BASE / "images" / "ia"
        if groupe.parts[:1] == ("phase-4",):
            phase = dossier_ia / "phase-4"
            serie = Path(*groupe.parts[1:])
            return fichiers, phase / "PNG" / serie, phase / "NPZ" / serie
        return fichiers, dossier_ia / groupe, dossier_ia / groupe / "NPZ"
    sortie = args.sortie or BASE / "images" / mode / groupe
    sortie.mkdir(parents=True, exist_ok=True)
    return fichiers, sortie


def numero(nom):
    return nom.rsplit("_", 1)[-1]


def associer(fichiers):
    dossier = fichiers[0].parent
    csv = {re.sub(r"^accel_(data_)?", "", p.stem): p for p in dossier.glob("accel_*.csv")}
    compte_csv = Counter(map(numero, csv))
    compte_wav = Counter(numero(p.stem) for p in dossier.glob("audio_*.wav"))
    par_numero = {numero(k): v for k, v in csv.items()}
    for wav in fichiers:
        nom = wav.stem.removeprefix("audio_")
        accel = csv.get(nom)
        n = numero(nom)
        if accel is None and wav.stem.startswith("audio_") and n.isdigit():
            if compte_csv[n] == compte_wav[n] == 1:
                accel = par_numero[n]
        yield wav, accel


def lire_accel(chemin):
    if chemin is None:
        return None
    mesures = np.loadtxt(chemin, delimiter=",", ndmin=2)
    if mesures.shape[1] != 4 or not np.isfinite(mesures).all():
        raise ValueError(f"CSV invalide : {chemin}")
    _, indices = np.unique(mesures[:, 0], return_index=True)
    mesures = mesures[indices]
    mesures[:, 0] = (mesures[:, 0] - mesures[0, 0]) / 1000
    return mesures


def spectres(wav):
    fs, audio = wavfile.read(wav)
    if audio.ndim > 1:
        audio = audio[:, 0]
    if len(audio) < 2:
        raise ValueError(f"Audio trop court : {wav}")
    audio = audio.astype(float)
    taille = min(1024, len(audio))
    freq, temps, puissance = signal.spectrogram(audio, fs, nperseg=taille,
                                                noverlap=taille // 2, nfft=1024)
    _, psd = signal.welch(audio, fs, nperseg=taille, nfft=1024)
    bande = freq <= 5000
    return fs, len(audio) / fs, freq[bande], temps, puissance[bande], psd[bande]


def db(puissance):
    return 10 * np.log10(np.maximum(puissance, 1e-12))

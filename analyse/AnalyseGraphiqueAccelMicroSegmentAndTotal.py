import os
import glob
import re
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from scipy import signal
from scipy.io import wavfile
from scipy.io.wavfile import WavFileWarning


#Il me faut
# Un Total donc tout un segment
# Une image par segment
#   - 3D Accel
#   - 2X 2D Accel (XY et YZ)
#   - Spectrogramme Audio
#   - PSD / Welch Audio


warnings.filterwarnings("ignore", category=WavFileWarning)

#Config
DOSSIER_SOURCE = "../acquisition/server-computer/uploads-6min20-normal"
DOSSIER_SORTIE = "analyse-uploads-6min20-normal"

DPI = 300
NPERSEG = 1024
FREQUENCE_MAX = 5000

#Limite graphique (None = auto)

LIMITE_X = None          # (-2, 2)
LIMITE_Y = None          # (-2, 2)
LIMITE_Z = None          # (-2, 2)

LIMITE_PSD = None        # (-50, 50)
LIMITE_SPECTRO = None    # (-80, 40)

LIMITE_TEMPS = None      # (0, 5)

os.makedirs(f"{DOSSIER_SORTIE}/Segments", exist_ok=True)

#Lire audio
def lire_audio(fichier):

    fs, audio = wavfile.read(fichier)
    # Conservation du premier canal si stéréo
    if audio.ndim > 1:
        audio = audio[:, 0]
    audio = audio.astype(np.float64)
    return fs, audio

#Lire accel
def lire_accel(fichier):

    df = pd.read_csv(fichier, header=None, names=["Temps", "X", "Y", "Z"])
    df = df.sort_values("Temps").drop_duplicates("Temps")
    if len(df) < 4:
        raise ValueError(f"Fichier trop court : {fichier}")

    #millisecondes -> secondes
    temps = (df["Temps"].to_numpy() - df["Temps"].iloc[0]) / 1000
    x = df["X"].to_numpy()
    y = df["Y"].to_numpy()
    z = df["Z"].to_numpy()
    return temps, x, y, z

#Génère les 5 graphiques
def generer_image(nom, fs, audio, temps, x, y, z, sortie, total=False):

    fig = plt.figure(figsize=(20, 12), layout="constrained")
    grille = fig.add_gridspec(2, 6)

    duree_audio = len(audio) / fs
    fs_accel = 1 / np.median(np.diff(temps))

    fig.suptitle(f"{nom}\n" f"Audio : {duree_audio:.2f} s | {fs} Hz  —  " f"Accéléromètre : {temps[-1]:.2f} s | {fs_accel:.2f} Hz (estimé)", fontsize=16)

    #Accel 3D
    ax_3d = fig.add_subplot(grille[0, 0:2], projection="3d")

    points = ax_3d.scatter(x, y, z, c=temps, cmap="viridis", s=5, alpha=0.8)

    ax_3d.set_title("Accélération XYZ - 3D")
    ax_3d.set_xlabel("X (g)")
    ax_3d.set_ylabel("Y (g)")
    ax_3d.set_zlabel("Z (g)")

    if LIMITE_X is not None:
        ax_3d.set_xlim(LIMITE_X)

    if LIMITE_Y is not None:
        ax_3d.set_ylim(LIMITE_Y)

    if LIMITE_Z is not None:
        ax_3d.set_zlim(LIMITE_Z)

    ax_3d.view_init(elev=25, azim=45)


    #Accel 2D XY
    ax_xy = fig.add_subplot(grille[0, 2:4])
    ax_xy.scatter(x, y, c=temps, cmap="viridis", s=5, alpha=0.8)

    ax_xy.set_title("Accélération - Projection XY")
    ax_xy.set_xlabel("X (g)")
    ax_xy.set_ylabel("Y (g)")
    ax_xy.set_aspect("equal", adjustable="box")
    ax_xy.grid(True)

    if LIMITE_X is not None:
        ax_xy.set_xlim(LIMITE_X)

    if LIMITE_Y is not None:
        ax_xy.set_ylim(LIMITE_Y)


    #Accel 2D YZ
    ax_yz = fig.add_subplot(grille[0, 4:6])
    ax_yz.scatter(y, z, c=temps, cmap="viridis", s=5, alpha=0.8)

    ax_yz.set_title("Accélération - Projection YZ")
    ax_yz.set_xlabel("Y (g)")
    ax_yz.set_ylabel("Z (g)")
    ax_yz.set_aspect("equal", adjustable="box")
    ax_yz.grid(True)

    if LIMITE_Y is not None:
        ax_yz.set_xlim(LIMITE_Y)

    if LIMITE_Z is not None:
        ax_yz.set_ylim(LIMITE_Z)

    # Colorbar commune aux trois graphiques
    fig.colorbar(points, ax=[ax_3d, ax_xy, ax_yz], label="Temps (s)", shrink=0.8)

    #Audio Spectrogramme
    ax_spectro = fig.add_subplot(grille[1, 0:3])
    nperseg = min(NPERSEG, len(audio))
    frequences, t, spectrogramme = signal.spectrogram(audio, fs=fs, nperseg=nperseg, noverlap=nperseg // 2)

    spectrogramme_db = 10 * np.log10(np.maximum(spectrogramme, 1e-12))

    image = ax_spectro.pcolormesh(t, frequences, spectrogramme_db, shading="auto", cmap="viridis")

    ax_spectro.set_title("Spectrogramme audio")
    ax_spectro.set_xlabel("Temps (s)")
    ax_spectro.set_ylabel("Fréquence (Hz)")

    ax_spectro.set_xlim(0, duree_audio)
    ax_spectro.set_ylim(0, min(FREQUENCE_MAX, fs / 2))

    ax_spectro.set_xscale("linear")
    ax_spectro.set_yscale("linear")

    if LIMITE_SPECTRO is not None:
        image.set_clim(*LIMITE_SPECTRO)

    if LIMITE_TEMPS is not None and not total:
        ax_spectro.set_xlim(LIMITE_TEMPS)

    fig.colorbar(image, ax=ax_spectro, label="DSP (dB/Hz, référence numérique)")


    #Audio Welch
    ax_psd = fig.add_subplot(grille[1, 3:6])
    frequences_psd, puissance = signal.welch(audio, fs=fs, nperseg=nperseg)

    puissance_db = 10 * np.log10(np.maximum(puissance, 1e-12))

    ax_psd.plot(frequences_psd, puissance_db)

    ax_psd.set_title("Densité spectrale de puissance - Welch")
    ax_psd.set_xlabel("Fréquence (Hz)")
    ax_psd.set_ylabel("DSP (dB/Hz, référence numérique)")

    ax_psd.set_xscale("linear")
    ax_psd.set_yscale("linear")

    ax_psd.set_xlim(0, min(FREQUENCE_MAX, fs / 2))

    if LIMITE_PSD is not None:
        ax_psd.set_ylim(LIMITE_PSD)

    ax_psd.grid(True)


    #Save
    fig.savefig(sortie, dpi=DPI, bbox_inches="tight")
    plt.close(fig)

    print(f"Image enregistrée : {sortie}")


#Récup Fichiers
fichiers_audio = glob.glob(f"{DOSSIER_SOURCE}/audio_*.wav")
fichiers_accel = glob.glob(f"{DOSSIER_SOURCE}/accel_*.csv")


def identifiant(fichier):

    nom = os.path.splitext(os.path.basename(fichier))[0]
    return re.sub(r"^(audio_|accel_data_|accel_)", "", nom)


def tri_naturel(nom):

    return [
        int(partie) if partie.isdigit() else partie
        for partie in re.split(r"(\d+)", nom)
    ]


audios = {
    identifiant(fichier): fichier
    for fichier in fichiers_audio
}

accels = {
    identifiant(fichier): fichier
    for fichier in fichiers_accel
}

segments = sorted(
    audios.keys() & accels.keys(),
    key=tri_naturel
)

for nom in audios.keys() - accels.keys():
    print(f"Audio sans accéléromètre : {nom}")

for nom in accels.keys() - audios.keys():
    print(f"Accéléromètre sans audio : {nom}")

print(f"Nombre de segments trouvés : {len(segments)}")

if not segments:
    raise SystemExit("Aucun segment audio/accéléromètre correspondant.")


#Variables pour Total
audio_total = []

temps_total = []
x_total = []
y_total = []
z_total = []

offset_temps = 0

fs_total = None
frequences_compatibles = True


#Pour chaque Segment
for segment in segments:

    fs, audio = lire_audio(audios[segment])

    temps, x, y, z = lire_accel(accels[segment])

    if len(audio) < 2:
        print(f"Audio trop court : {segment}")
        continue

    # Vérification de la fréquence audio
    if fs_total is None:
        fs_total = fs

    elif fs != fs_total:
        frequences_compatibles = False

    # Génération de l'image du segment
    generer_image(nom=f"Segment {segment}", fs=fs, audio=audio, temps=temps, x=x, y=y,z=z, sortie=f"{DOSSIER_SORTIE}/Segments/segment_{segment}.png")

    # Ajout des données au total
    audio_total.append(audio)

    temps_total.append(temps + offset_temps)

    x_total.append(x)
    y_total.append(y)
    z_total.append(z)

    # Décalage temporel pour le prochain segment
    dt = np.median(np.diff(temps))

    offset_temps += temps[-1] + dt


#Pour le Total
if audio_total and frequences_compatibles:

    generer_image(nom="TOTAL - Acquisition complète", fs=fs_total, audio=np.concatenate(audio_total), temps=np.concatenate(temps_total), x=np.concatenate(x_total), y=np.concatenate(y_total), z=np.concatenate(z_total), sortie=f"{DOSSIER_SORTIE}/TOTAL.png", total=True)

elif not frequences_compatibles:
    print("TOTAL impossible : fréquences audio différentes.")
print("Traitement terminé !")

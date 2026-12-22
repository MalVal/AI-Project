"""Rapports annotés par segment et synthèse de l'acquisition."""
import numpy as np
from matplotlib.figure import Figure

from signaux import arguments, associer, db, lire_accel, spectres


def projections(fig, grille, mesures):
    temps, x, y, z = mesures.T
    vue = fig.add_subplot(grille[0, :2], projection="3d")
    points = vue.scatter(x, y, z, c=temps, s=6, cmap="viridis")
    vue.set(title="Accélération XYZ", xlabel="X (g)", ylabel="Y (g)", zlabel="Z (g)")
    axes = [vue]
    for debut, a, b, noms in [(2, x, y, "XY"), (4, y, z, "YZ")]:
        ax = fig.add_subplot(grille[0, debut:debut + 2])
        ax.scatter(a, b, c=temps, s=6, cmap="viridis")
        ax.set(title=f"Projection {noms}", xlabel=f"{noms[0]} (g)",
               ylabel=f"{noms[1]} (g)", aspect="equal")
        ax.grid(alpha=0.25)
        axes.append(ax)
    fig.colorbar(points, ax=axes, label="Temps (s)", shrink=0.8)


def rapport(destination, titre, fs, duree, freq, puissance, psd, mesures, bornes=None):
    accel = mesures is not None
    fig = Figure(figsize=(16, 9 if accel else 5), layout="constrained")
    grille = fig.add_gridspec(2 if accel else 1, 6)
    fig.suptitle(f"{titre}   •   Audio {duree:.2f} s à {fs} Hz", fontsize=16)
    if accel:
        projections(fig, grille, mesures)

    ax = fig.add_subplot(grille[-1, :3])
    if bornes is None:
        bornes = np.linspace(0, duree, puissance.shape[1] + 1)
    limites = np.r_[0, (freq[:-1] + freq[1:]) / 2, freq[-1]]
    image = ax.pcolormesh(bornes, limites, db(puissance), cmap="viridis")
    ax.set(title="Spectrogramme", xlabel="Temps (s)", ylabel="Fréquence (Hz)")
    fig.colorbar(image, ax=ax, label="Puissance (dB/Hz)")
    ax = fig.add_subplot(grille[-1, 3:])
    ax.plot(freq, db(psd), linewidth=1)
    ax.set(title="Densité spectrale de puissance (Welch)", xlabel="Fréquence (Hz)",
           ylabel="Puissance (dB/Hz)", xlim=(0, freq[-1]))
    ax.grid(alpha=0.25)
    fig.savefig(destination, dpi=140)
    fig.clear()


def main():
    fichiers, sortie = arguments("analyse")
    segments = sortie / "Segments"
    segments.mkdir(exist_ok=True)
    # Limiter la mémoire de la synthèse, même pour une heure d'acquisition.
    colonnes = max(1, 2400 // len(fichiers))
    spectrogrammes, accelerations = [], []
    bornes = [0.0]
    frequences = set()
    duree_totale = 0
    somme_psd = 0
    for wav, csv in associer(fichiers):
        fs, duree, freq, puissance, psd = spectres(wav)
        mesures = lire_accel(csv)
        rapport(segments / f"{wav.stem}.png", wav.stem, fs, duree, freq,
                puissance, psd, mesures)
        if mesures is not None:
            mesures[:, 0] += duree_totale
            accelerations.append(mesures)
        else:
            print(f"{wav.name} sans accéléromètre associé")
        frequences.add(fs)
        duree_totale += duree
        if len(frequences) > 1:
            continue
        somme_psd += psd * duree
        blocs = np.array_split(puissance, min(colonnes, puissance.shape[1]), axis=1)
        tailles = [b.shape[1] for b in blocs]
        bornes.extend(duree_totale - duree + duree * np.cumsum(tailles) / puissance.shape[1])
        spectrogrammes.append(np.column_stack([b.mean(axis=1) for b in blocs]))

    if len(frequences) == 1 and len(fichiers) > 1:
        mesures = np.vstack(accelerations) if accelerations else None
        rapport(sortie / "TOTAL.png", f"Synthèse de {len(fichiers)} segments",
                fs, duree_totale, freq, np.hstack(spectrogrammes),
                somme_psd / duree_totale, mesures, bornes)
    elif len(frequences) > 1:
        print("Synthèse ignorée car les fréquences d’échantillonnage diffèrent.")
    print(f"{len(fichiers)} rapports dans {sortie}")


if __name__ == "__main__":
    main()

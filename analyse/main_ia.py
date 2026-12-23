import numpy as np
from matplotlib.figure import Figure

from signaux import arguments, associer, db, lire_accel, spectres


def main():
    fichiers, sortie, archives = arguments("ia")
    archives.mkdir(parents=True, exist_ok=True)
    for nom in ("Spectrogramme", "PSD"):
        (sortie / nom).mkdir(parents=True, exist_ok=True)

    fig = Figure(figsize=(5.12, 2.56), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    for wav, csv in associer(fichiers):
        fs, duree, freq, temps, puissance, psd = spectres(wav)
        donnees = dict(fs=fs, duree=duree, frequences=freq, temps=temps,
                       spectrogramme=puissance.astype(np.float32),
                       spectrogramme_db=db(puissance).astype(np.float32),
                       psd=psd.astype(np.float32))
        if csv is not None:
            donnees["accelerometre"] = lire_accel(csv)
        np.savez_compressed(archives / f"{wav.stem}.npz", **donnees)

        ax.clear()
        ax.set_axis_off()
        ax.imshow(db(puissance), origin="lower", aspect="auto", interpolation="nearest",
                  cmap="viridis", vmin=-80, vmax=40)
        fig.savefig(sortie / "Spectrogramme" / f"{wav.stem}.png")

        ax.clear()
        ax.set_axis_off()
        ax.plot(freq, db(psd), linewidth=1)
        ax.set(xlim=(0, freq[-1]), ylim=(-80, 40))
        fig.savefig(sortie / "PSD" / f"{wav.stem}.png")
    print(f"{len(fichiers)} paires d'images dans {sortie} et {len(fichiers)} NPZ dans {archives}")


if __name__ == "__main__":
    main()

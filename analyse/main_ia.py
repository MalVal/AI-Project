"""Images audio sans annotations, à dimensions et couleurs constantes."""
from matplotlib.figure import Figure

from signaux import arguments, db, spectres


def main():
    fichiers, sortie = arguments("ia")
    for nom in ("Spectrogramme", "PSD"):
        (sortie / nom).mkdir(exist_ok=True)

    fig = Figure(figsize=(5.12, 2.56), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    for wav in fichiers:
        _, _, freq, puissance, psd = spectres(wav)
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
    print(f"{len(fichiers)} paires d'images dans {sortie}")


if __name__ == "__main__":
    main()

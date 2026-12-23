# Analyse des acquisitions

Depuis la racine du dépôt avec Python 3.10 ou plus récent, lancer les commandes suivantes. Si nécessaire, créer d’abord l’environnement avec `python3 -m venv analyse/.venv`.

```bash
source analyse/.venv/bin/activate
python -m pip install -r analyse/requirements.txt
python analyse/main_analyse.py
python analyse/main_ia.py
```

Par défaut, les deux scripts lisent les huit WAV de `acquisition/server-computer/phase-1/uploads-1min20-normal`. Pour choisir une autre série, passer un dossier ou un seul WAV. La lecture se limite au dossier indiqué. Les CSV associés sont facultatifs.

```bash
python analyse/main_analyse.py acquisition/server-computer/phase-4/uploads-normal --limite 5 --sortie analyse/images/essai
python analyse/main_ia.py acquisition/server-computer/phase-4/uploads-normal
```

Les répertoires de sortie sont créés automatiquement. Les fichiers de même nom sont remplacés. Utiliser une sortie distincte pour un essai partiel afin de ne pas mélanger les résultats.

- `images/analyse/<phase>/<série>/Segments/` contient les graphiques annotés. Les CSV accel_data_ ou accel_ sont associés par identifiant complet, puis par numéro unique dans le dossier. Les colonnes attendues sont le temps en millisecondes et X, Y, Z en g, sans en-tête.
- `TOTAL.png` résume plusieurs WAV de même fréquence. Les segments sont juxtaposés sans les pauses. La PSD est pondérée par durée et le spectrogramme est moyenné par blocs pour limiter la mémoire.
- En phase 4, `main_ia.py` écrit dans `images/ia/phase-4/PNG/<série>/` et `images/ia/phase-4/NPZ/<série>/`. Avec `--sortie`, les dossiers `PNG/` et `NPZ/` sont créés directement dans le répertoire choisi. Pour les autres phases sans option, les PNG gardent leur emplacement et les archives vont dans le sous-dossier `NPZ/` de la série.
- Chaque archive porte le nom du WAV et contient `fs` (Hz), `duree` (s), `frequences` (Hz), `temps` (s), `spectrogramme` et `spectrogramme_db` (fréquence × temps), `psd` (puissance par Hz) et, si un CSV est associé, `accelerometre` (temps relatif en secondes, X, Y, Z).
- Les PNG sont répartis dans deux dossiers, `Spectrogramme` et `PSD`. Chaque WAV donne deux PNG de 512 × 256 pixels sans annotations. Le temps couvre chaque segment en entier. La plage de couleur et celle de la PSD sont fixes de −80 à 40 dB/Hz. Les amplitudes restent en unités numériques du WAV. Utiliser des enregistrements de même format et fréquence pour les comparer.
- `signaux.py` utilise le premier canal, une fenêtre de 1 024 échantillons au maximum et 50 % de recouvrement. La fréquence maximale vaut 5 kHz ou la moitié de la fréquence d’échantillonnage si elle est inférieure.
- `donnees/` conserve les entrées locales Audio et Accelerometre. `Deprecated/` conserve les anciens scripts, notes, archive ZIP et résultats avec leurs noms d’origine. Ces deux dossiers et les images générées sont ignorés par Git.

# Phase 4 — Que distinguent le microphone, l’accéléromètre et le capteur de passage ?

**8 724 segments · 4 h 24 min 56 s de son · 312 063 points XYZ · 43 620 passages Reed**

| Question | Ce que montrent les mesures |
|---|---|
| Les trois essais normaux sont-ils interchangeables ? | **Non.** Normal et Normal 42 min ont la même cadence médiane, mais le second a une amplitude sonore numérique 8,1 fois supérieure. Normal 1 h tourne à une cadence plus élevée. |
| Qu’observe-t-on avec les feuilles ? | Par rapport à Normal, davantage d’énergie sous 125 Hz et un nuage un peu plus étalé selon Z. Les deux autres témoins normaux ont déjà davantage de graves. |
| Qu’observe-t-on avec le serrage ? | **Trois ralentissements prolongés** et une dispersion des accélérations qui diminue quand la cadence baisse. La médiane de cadence masque ces épisodes. |
| Quelle ligne mérite le plus de prudence ? | L’alignement à +4 g sur Y correspond au plafond de mesure. Les raies audio à 1, 2 et 3 kHz existent aussi dans les trois essais normaux. |

[Les trois témoins](#les-trois-témoins) · [Feuilles](#feuilles) · [Serrage](#serrage) · [Lignes audio](#lignes-audio) · [Points XYZ](#points-xyz) · [Conséquences pour l’ia](#conséquences-pour-lia) · [Méthode](#méthode)

## Les trois témoins

Chaque ligne résume une acquisition. Les valeurs entre crochets délimitent les 80 % centraux des segments, du 10ᵉ au 90ᵉ percentile. Les durées additionnent les WAV, ce qui explique les écarts avec les noms des dossiers. Cliquer sur une série pour ouvrir son rapport global local.

| Série | Date | WAV et CSV appariés | Durée audio | Passages/min | RMS audio centré | Dispersion XYZ (g) |
|---|---|---:|---:|---:|---:|---:|
| [Normal](images/analyse/phase-4/uploads-normal/TOTAL.png) | 17/12/2026 | 1 375 | 42:16 | 162,9 [161,7–164,7] | 1,19 [0,85–2,87] | 1,412 [1,308–1,528] |
| [Normal 42 min](images/analyse/phase-4/uploads-normal-42min/TOTAL.png) | 17/12 | 1 377 | 42:24 | 162,9 [160,3–164,8] | 9,66 [8,99–10,80] | 1,319 [1,212–1,433] |
| [Normal 1 h](images/analyse/phase-4/uploads-normal-1h/TOTAL.png) | 16/12 | 1 899 | 55:50 | 170,6 [167,5–173,2] | 9,23 [8,48–10,76] | 1,449 [1,039–1,684] |
| [Feuilles](images/analyse/phase-4/uploads-avec-feuilles/TOTAL.png) | 17/12 | 2 852 | 86:51 | 164,7 [162,7–166,0] | 1,77 [1,24–2,50] | 1,436 [1,291–1,599] |
| [Serrage](images/analyse/phase-4/uploads-serrage-40min/TOTAL.png) | 16/12 | 1 221 | 37:35 | 164,7 [149,9–171,5] | 8,07 [7,15–9,65] | 1,254 [1,023–1,547] |

![Évolution comparée de la cadence, du son et de la dispersion des accélérations](figures-phase-4/evolution.png)

Chaque point des courbes résume environ 1/60 de l’essai. À 50 %, on est à mi-parcours de chaque série. Les essais n’ont pas démarré simultanément.

- **Normal et Normal 42 min.** Même cadence médiane, écart audio de 18,2 dB sur les amplitudes médianes. Dans Normal, le RMS passe de 2,75 au premier quart à 1,02 au deuxième, alors que la dispersion XYZ passe seulement de 1,42 à 1,39 g. Le changement de niveau sonore n’a donc pas d’équivalent de même ampleur dans l’accélération.
- **Normal 42 min et Normal 1 h.** Leurs niveaux sonores sont proches. La cadence médiane par quart monte de 161,0 à 163,8 pour le premier et descend de 172,0 à 168,3 pour le second. Normal 1 h présente aussi la plus grande variabilité de dispersion XYZ parmi les témoins.
- **Normal et Normal 1 h.** La dispersion médiane diffère de 0,037 g seulement, malgré une différence de 7,8 passages/min et un niveau audio multiplié par 7,8. Un seuil unique sur le volume classerait différemment des acquisitions toutes deux étiquetées normales.

Le gain effectif, le placement du microphone, le bruit ambiant et la charge sont des explications possibles. Les noms des fichiers ne suffisent pas à les départager.

## Feuilles

Le témoin le plus proche dans le temps est Normal, enregistré le 17 décembre à 12 h 00 après la fin de Feuilles vers 11 h 59. Tous deux ont de faibles niveaux numériques. Voici les proportions de puissance calculées séparément dans chaque segment, puis résumées par leur médiane.

| Série | Sous 125 Hz | Sous 1 kHz | De 2 à 4 kHz |
|---|---:|---:|---:|
| Normal | 15,8 % | 52,2 % | 29,7 % |
| Normal 42 min | 47,2 % | 90,2 % | 5,2 % |
| Normal 1 h | 38,7 % | 86,8 % | 6,7 % |
| Feuilles | 27,3 % | 67,8 % | 20,4 % |
| Serrage | 36,7 % | 83,7 % | 8,5 % |

**Face à Normal**, le RMS médian augmente de 48 %, la part sous 125 Hz gagne 11,5 points et la dispersion XYZ augmente de 1,7 %. Le déplacement vers les graves reste visible quand on compare à cadence similaire. Sur Z, l’écart-type médian passe de 0,387 à 0,419 g. Sur X, il diminue légèrement.

**Face aux deux autres témoins**, le sens de la différence audio s’inverse. Les feuilles produisent dans cet essai une proportion de graves intermédiaire. Les données ne permettent pas d’attribuer une raie particulière au frottement des feuilles. Au fil de l’essai, la cadence varie peu, de 165,2 à 163,4 passages/min entre le premier et le dernier quart. Le RMS médian progresse de 1,47 à 1,87.

## Serrage

La cadence médiane est presque identique à celle de Feuilles. Sa distribution est bien plus large. **23,4 %** des segments de Serrage passent sous 160 passages/min, contre 0 % pour Normal et Feuilles, 7,8 % pour Normal 42 min et 0,1 % pour Normal 1 h. Ce seuil descriptif a été choisi après observation.

| Épisode sous 160 passages/min | Segments inclus | Temps Reed approximatif | Cadence médiane | Dispersion XYZ médiane |
|---|---:|---:|---:|---:|
| Début | 0–174 | 00:01–05:42 | 154,0 | 1,117 g |
| Creux central | 667–677 | 20:42–21:05 | 139,7 | 0,965 g |
| Fin | 1 126–1 220 | 34:14–37:31 | 144,8 | 1,031 g |

Le minimum isolé tombe à 125,7 passages/min au [segment 176](images/analyse/phase-4/uploads-serrage-40min/Segments/audio_20261216_135458_176.png), juste après deux segments très sonores. Plus tard, la cadence passe de 171,8 au [segment 1 120](images/analyse/phase-4/uploads-serrage-40min/Segments/audio_20261216_142321_1120.png) à 147,7 au [segment 1 130](images/analyse/phase-4/uploads-serrage-40min/Segments/audio_20261216_142339_1130.png). Elle reste basse jusqu’à la fin. La médiane du dernier quart, 169,8, masque cette chute tardive.

Dans Serrage, la corrélation de rang de Spearman avec la cadence vaut **+0,61 pour le RMS et +0,59 pour la dispersion XYZ**. Dans les trois témoins, la seconde corrélation ne dépasse pas +0,24. Une partie de la différence de vibration accompagne donc la vitesse. Les données ne donnent ni l’effort appliqué ni le moment exact d’une intervention.

### Comparaisons à cadence similaire

Pour chaque paire, on regroupe les segments par tranche d’un passage/min avec au moins dix segments de chaque côté. On soustrait les médianes dans chaque tranche puis on prend la médiane des écarts. Une valeur positive indique que l’essai dépasse le témoin. Les effectifs donnent le nombre de segments retenus de chaque côté.

| Essai − témoin | Tranches retenues | Effectif essai / témoin | Δ RMS | Δ XYZ (g) | Δ part sous 125 Hz |
|---|---|---:|---:|---:|---:|
| Feuilles − Normal | [161, 166[ | 2 558 / 1 342 | +0,58 | +0,011 | +11,4 points |
| Feuilles − Normal 42 min | [161, 168[ | 2 809 / 1 165 | −7,94 | +0,098 | −19,9 points |
| Feuilles − Normal 1 h | [165, 170[ | 1 026 / 763 | −7,33 | +0,113 | −17,0 points |
| Serrage − Normal | [161, 166[ | 463 / 1 342 | +6,38 | −0,157 | +18,5 points |
| Serrage − Normal 42 min | [161, 168[ | 511 / 1 165 | −1,62 | −0,069 | −12,1 points |
| Serrage − Normal 1 h | [165, 175[ | 567 / 1 849 | −0,39 | −0,025 | −0,3 point |

Le sens de l’écart XYZ reste cohérent avec les trois références, mais son ampleur varie. À cadence comparable avec Normal 1 h, enregistré le même jour, Serrage s’en rapproche nettement. Cette comparaison exclut les ralentissements les plus prononcés. Il faut donc conserver aussi la chronologie.

## Lignes audio

![Cinq segments représentatifs, même échelle de couleur et zoom de 0 à 400 Hz](figures-phase-4/segments.png)

À gauche, le spectrogramme entier. À droite, les mêmes données sous 400 Hz. Chaque exemple est proche des médianes de cadence, de RMS et de dispersion XYZ de sa série. La même couleur correspond ici au même niveau numérique. Dans les rapports individuels, la palette s’adapte à chaque graphique.

| Ce qu’on voit | Comment le lire |
|---|---|
| Ligne horizontale claire | Une fréquence apporte de l’énergie pendant plusieurs fenêtres successives. Sa hauteur indique la fréquence, sa couleur la puissance. |
| Plusieurs lignes régulièrement espacées | Elles peuvent appartenir à la famille d’harmoniques d’un phénomène périodique. Il faut vérifier si leur espacement suit la cadence. |
| Trace verticale claire sur plusieurs fréquences | Changement rapide, impulsion ou rupture de signal. Vérifier la forme d’onde et les limites numériques avant de conclure à un choc. |
| Bande noire verticale | Peu de variation dans la fenêtre. Un signal bloqué au plafond peut aussi devenir sombre après retrait de sa moyenne. |
| Tache ou point clair isolé | Énergie localisée dans une fenêtre et une bande de fréquences. Une tache occupe plusieurs pixels à cause du rendu. |
| Pic dans la courbe PSD | Fréquence concentrant de la puissance en moyenne. La PSD seule ne dit pas quand elle est apparue. |

![Spectres médians, zoom sur les basses fréquences et comparaison après normalisation](figures-phase-4/spectres.png)

### Pourquoi un pic à 47 Hz peut correspondre à une raie proche de 50 Hz

À 8 000 échantillons/s, une fenêtre de 1 024 points dure 128 ms et sépare les cases de **7,8125 Hz**. Les deux cases autour de 50 Hz sont 46,875 et 54,6875 Hz. Les fenêtres avancent de 64 ms. Pour préciser les pics, le graphique central utilise les WAV entiers avec une fenêtre de Hann et une FFT sur 16 384 points. La grille de 0,488 Hz est plus fine, mais la précision physique reste limitée par la durée du segment.

- **Autour de 2,9 Hz.** Les cadences médianes correspondent à environ 2,71 à 2,84 passages/s. Une composante basse proche de cette cadence est plausible. Le premier pic de la PSD standard à 7,8 Hz ne suffit pas pour estimer la rotation. Le capteur Reed donne une mesure directe des passages.
- **49,8, 100,1 et 149,9 Hz.** Ces trois raies sont particulièrement nettes dans Normal et Feuilles. Elles sont compatibles avec une composante périodique proche de 50 Hz et ses multiples. Une origine électrique est possible. Un enregistrement avec le moteur arrêté aiderait à la vérifier.
- **Autour de 55, 109 et 273 Hz.** Normal 42 min montre plusieurs pics voisins. Dans le zoom, on distingue notamment 56,6, 106,0, 108,9 et 271,5 Hz. La raie vers 271 Hz existe aussi dans Normal 1 h et Serrage. Elle ne suffit pas à reconnaître un serrage.
- **1 000, 2 000 et 3 000 Hz.** Ces raies ressortent dans les cinq séries. À 1 kHz, le pic dépasse les deux cases situées à ±23,4 Hz d’environ 5 à 6 dB dans Normal et Feuilles, contre 16 à 18 dB dans les trois autres séries. Cette différence traverse les étiquettes. Il faudrait une prise de référence du montage pour en identifier la source.

### Deux événements à inspecter avant d’entraîner l’IA

![Écrêtage dans Normal 42 min et Serrage, avec un segment de comparaison](figures-phase-4/impulsions.png)

La ligne supérieure montre les valeurs WAV brutes. Les plateaux à 0 ou 255 sont visibles dans [Normal 42 min nº 1 370](images/analyse/phase-4/uploads-normal-42min/Segments/audio_20261217_141450_1370.png) et [Serrage nº 174](images/analyse/phase-4/uploads-serrage-40min/Segments/audio_20261216_135455_174.png). Ils touchent respectivement **16,4 % et 9,3 %** des échantillons. Dans le premier, la zone sombre vers 0,5 s correspond au plateau à zéro. Comparer avec [Serrage nº 689](images/analyse/phase-4/uploads-serrage-40min/Segments/audio_20261216_141041_689.png).

Au moins un échantillon atteint une borne dans 2 WAV de Normal 42 min, 27 de Normal 1 h et 14 de Serrage. Aucun dans Normal et Feuilles. Un seul point à la borne est un signal à vérifier. Les plateaux prolongés sont beaucoup plus probants. Ces événements restent dans les exports.

## Points XYZ

![Projections XY et ZY de toutes les acquisitions, mêmes limites pour les cinq séries](figures-phase-4/nuages.png)

Chaque point regroupe les trois mesures d’un même instant. Dans les rapports individuels, la couleur suit le temps du violet au jaune. Dans cette comparaison, elle identifie la série. La première rangée place X à l’horizontale, la seconde Z. Y reste vertical sur les deux rangées pour montrer le plafond. Dans le rapport classique, la projection YZ place Y à l’horizontale.

- **Deux branches en haut du XY.** À accélération Y voisine, X prend souvent deux valeurs distinctes. Cette forme se répète dans les trois témoins. Elle est compatible avec des phases différentes d’un cycle. Une projection seule ne donne pas le sens du mouvement.
- **Colonne au-dessus de Z ≈ 1 g.** Pour les valeurs positives élevées de Y, Z reste relativement concentré. Sa moyenne, proche de 0,98 g dans les cinq séries, est compatible avec la gravité projetée sur Z. Le nuage décrit des accélérations, pas la trajectoire spatiale d’une pièce.
- **Amas autour de Y ≈ −2 g.** Les points forment une bande épaisse qui descend sous −2 g. Ce niveau ne correspond pas à la borne basse du capteur configuré en ±4 g.
- **Ligne droite à Y ≈ +4 g.** Le code convertit des valeurs signées sur 12 bits en divisant par 512. La plus grande valeur est 2 047 / 512 = 3,998 g. Plusieurs accélérations réelles peuvent donc donner exactement la même valeur enregistrée. On perd l’amplitude au-delà du plafond.
- **Points écartés.** Un point éloigné peut marquer une secousse, une phase rare du cycle ou une perturbation. Les séries longues accumulent mécaniquement davantage de points. Comparer les proportions et la dispersion, en plus de la densité visuelle.

| Série | Points XYZ | Écart-type X / Y / Z médian (g) | Points aux bornes sur Y | Part |
|---|---:|---|---:|---:|
| Normal | 49 782 | 0,424 / 1,284 / 0,387 | 168 | 0,34 % |
| Normal 42 min | 49 946 | 0,342 / 1,249 / 0,222 | 503 | 1,01 % |
| Normal 1 h | 65 760 | 0,402 / 1,351 / 0,276 | 1 395 | 2,12 % |
| Feuilles | 102 295 | 0,412 / 1,307 / 0,419 | 1 158 | 1,13 % |
| Serrage | 44 280 | 0,351 / 1,175 / 0,237 | 363 | 0,82 % |

Toutes ces valeurs aux bornes sont positives sauf un point à −4 g dans Serrage. Aucun point X ou Z n’atteint une borne. **Normal 1 h atteint le plafond le plus souvent.** Compter les points alignés ne permet donc pas de déduire la présence d’un défaut.

Les CSV contiennent une mesure environ toutes les 51 ms, soit 19,6 mesures/s et environ sept points par passage. Les oscillations au-delà d’environ 9,8 Hz peuvent se replier vers les basses fréquences. On ne peut pas valider directement la raie audio de 50 Hz avec ces CSV.

## Conséquences pour l’IA

1. **Tester d’abord les témoins entre eux.** Entraîner sur deux séries normales et vérifier le taux de fausses alertes sur la troisième, en permutant les rôles. Une forte erreur sur Normal seul indiquerait une sensibilité aux conditions d’enregistrement.
2. **Garder ensemble les deux images et les segments voisins.** Séparer les acquisitions avant de répartir les images entre entraînement et test. Les deux images issues du même WAV partagent le même signal.
3. **Comparer le niveau brut et le spectre normalisé.** Mesurer ce qui reste après division de chaque PSD par sa puissance totale. Garder la cadence Reed comme variable séparée pour distinguer vitesse et contenu spectral.
4. **Contrôler les événements extrêmes.** Évaluer les résultats avec et sans les 43 WAV touchant une borne. Préserver les originaux. Les fluctuations du capteur et les changements de niveau peuvent servir de raccourcis au modèle.
5. **Répéter Feuilles et Serrage dans plusieurs sessions.** Une seule acquisition par condition ne permet pas de mesurer la généralisation à une nouvelle prise. Conserver emplacement, gain et charge, documenter les interventions et ajouter une prise moteur arrêté.

## Méthode

- Les cinq dossiers demandés de [phase 4](../acquisition/server-computer/phase-4/) ont été traités en entier. La série avec microphone décalé est hors périmètre. Aucun segment n’a été retiré des statistiques globales. Les fenêtres voisines d’une même session ne constituent pas des répétitions indépendantes.
- Les [passages Reed](../acquisition/raspberry-pi/code/Threads/MainThread.cpp) sont regroupés par [cinq](../acquisition/raspberry-pi/code/Configuration.h). Pour le segment i, la cadence vaut 60 000 divisé par la durée moyenne en ms entre passages. Le premier segment utilise les quatre intervalles disponibles. Une conversion en tours moteur/min exigerait de connaître le rapport entre passage et tour moteur.
- Les identifiants WAV et CSV sont complets et consécutifs dans chaque série. Les horloges du Reed, du microphone et de l’accéléromètre diffèrent. Les comparaisons se font par segment. Les temps des rapports globaux juxtaposent les WAV. La synthèse réduit les colonnes temporelles, ce qui peut masquer un événement bref.
- Le [microphone](../acquisition/arduino-microphone/arduino-microphone.ino) produit des WAV mono 8 bits à 8 kHz. RMS centré = racine de la moyenne des carrés après retrait de la moyenne. Les dB expriment un niveau numérique relatif, sans étalonnage acoustique. La puissance de bande est la somme des cases Welch de la bande divisée par la somme totale pour les proportions. Les spectres comparatifs utilisent la médiane des segments, tandis que TOTAL.png utilise une moyenne pondérée par durée.
- Pour chaque CSV, la dispersion XYZ vaut √(σX² + σY² + σZ²), avec les écarts-types calculés autour des moyennes du segment. La conversion et la cadence de lecture figurent dans [Accelerometer.cpp](../acquisition/raspberry-pi/code/Threads/Workers/Accelerometer.cpp).
- Les figures de ce document sont conservées dans [figures-phase-4](figures-phase-4/). Les exports détaillés restent locaux dans [Analyse](images/analyse/phase-4/) et [IA](images/ia/phase-4/). Le script IA génère une archive numérique dans `NPZ/<série>/` et place dans `PNG/<série>/` deux images de 512 × 256 pixels par WAV, sans axes ni texte. Il ne lance aucun entraînement.

### Refaire les exports depuis la racine du projet

```bash
source analyse/.venv/bin/activate
for serie in normal normal-42min normal-1h avec-feuilles serrage-40min
do
    dossier="acquisition/server-computer/phase-4/uploads-$serie"
    python analyse/main_ia.py "$dossier"
    python analyse/main_analyse.py "$dossier"
done
```

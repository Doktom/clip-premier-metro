# Clip « Premier métro » : reprise

Branche : `main`

## Demande
Clip du morceau entier (2 min 47), poétique, lumineux, onirique, « bien perché »,
avec des images qui suivent les paroles. Aquarelle, 16:9, sans texte.
L'échantillon de 30 s a plu.

## Fichiers (OneDrive, dossier `Vidéos\Clip - Premier metro`)
- `Premier métro.mp3`
- `premier-metro_echantillon_30s.mp4`
- `images\echantillon\` : 6 images
- `images\nouvelles\` : 23 images
- `transcription-minutee.txt` : transcription automatique avec minutage (approximative)

Les paroles exactes ont été collées dans la conversation d'origine : les recoller si besoin.

## Magnific (dans Chrome)
Projet « Clip - Premier métro ». Images : Google Nano Banana 2.1, 1K, 16:9,
mode « Relax » (affiché sans crédits), image du personnage dans le métro en référence.
Ne pas passer par le connecteur Magnific : il consomme des crédits.

## État
- Fait : échantillon 30 s, 29 images générées et téléchargées.
- Pas fait : contrôle des 23 nouvelles images, montage complet.

## Prochaine étape
1. Contrôler les 23 images, refaire les ratées.
2. Les ordonner selon les paroles, environ 6 s par plan, calées sur la transcription.
   Ordre prévu : quai, métro, verres, plafond du monde, pluie bleue, éléphants, lundi,
   ennui, souvenirs, cœurs, étoile du berger, dernier verre, marche arrière, veste,
   portrait, goût perdu, jungle, flammes, croissants de lune, danse, armoire, saut.
   Après environ 2:07 (a priori sans paroles) : escalier, labyrinthe, puis les plans
   du ciel et des nuages et la gare face au soleil pour finir.
3. Monter avec `montage.py` (aujourd'hui réglé pour 6 images et 30 s : à étendre).

## Montage
Python avec `numpy`, `pillow`, `imageio-ffmpeg`.
`montage.py <dossier_medias> <sortie.mp4>`, images attendues dans
`<dossier_medias>\ordre\0.png` à `5.png`.

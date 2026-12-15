# Visualisation des nuages de points d’une éponge sous-marine, avec et sans masque

**Page en ligne : https://hajar-khettou.github.io/eponge-3d/**

![Les trois nuages de l’éponge en rotation](gifs/7_comparaison_cote_a_cote.gif)

Ce projet reconstruit en 3D une éponge jaune branchue à partir de photos sous-marines, par photogrammétrie (*Structure from Motion*) avec COLMAP. Il compare deux méthodes :

- **sans masque** : on reconstruit toute la scène, puis on isole l’éponge dans le nuage de points ;
- **avec masque** : on ne détecte des points que dans un masque de l’éponge dessiné sur chaque photo.

## Données

- 169 photos sous-marines de 5568 × 4872 pixels, prises tout autour de l’éponge, avec une mire de couleurs dans le champ.
- Reconstruction avec [COLMAP](https://colmap.github.io/) via `pycolmap`, une seule caméra, modèle `OPENCV`.
- Les 169 photos ont toutes été recalées dans le modèle.

## Méthode 1 : sans masque

| Étape | Script | Ce qu’il fait | Résultat |
|---|---|---|---|
| 1 | `sfm.py` | Extraction SIFT sur les images entières (6 000 points max par image, images réduites à 2 000 px), appariement exhaustif, reconstruction incrémentale | `work/nuage_epars_0.ply`, 94 994 points (toute la scène) |
| 2 | `isoler_eponge.py` | Garde les points jaune-orangé (seuils de teinte, saturation et luminosité), puis le plus grand groupe de points voisins (distance < 0,5) | `work/eponge_isolee.ply`, 2 792 points |

## Méthode 2 : avec masque

| Étape | Script | Ce qu’il fait | Résultat |
|---|---|---|---|
| 1 | `1_masques.py` | Masque binaire de l’éponge sur chaque photo : seuillage de couleur HSV, fermeture morphologique, suppression des zones < 1 500 px, dilatation | `masks/*.png` |
| 2 | `2_detection.py` | Extraction SIFT dans le masque uniquement (10 000 points max par image, images jusqu’à 4 000 px, seuil 0,004), appariement exhaustif | `work2/db.db` |
| 3 | `3_triangulation.py` | Triangulation des points en gardant fixes les positions de caméra de la méthode 1 | `work2/eponge_masquee.ply`, 4 686 points |
| 4 | `4_filtre.py` | Même filtre couleur et même sélection du plus grand groupe que la méthode 1 | `work2/eponge_finale.ply`, 3 480 points |

Les deux méthodes partagent les mêmes positions de caméra : leurs nuages sont dans le même repère et se superposent directement.

## Visualisation

| Outil | Usage |
|---|---|
| `5_visualiser.py` | Affiche les 4 nuages côte à côte dans une fenêtre 3D matplotlib (`python3 5_visualiser.py`), ou un seul nuage (`python3 5_visualiser.py work2/eponge_finale.ply`) |
| `6_gifs.py` | Génère les animations 360° du dossier `gifs/` à partir des fichiers `.ply` |
| CloudCompare | Les mêmes fichiers `.ply` ouverts sous le même angle (captures dans `img/`) |

## Résultats

| Nuage | Méthode | Points | Espacement médian* |
|---|---|---:|---:|
| Nuage complet | Sans masque | 94 994 | — |
| Éponge isolée | Sans masque | 2 792 | 0,044 |
| Avant filtre | Avec masque | 4 686 | 0,038 |
| Après filtre | Avec masque | 3 480 | 0,040 |

\* Distance médiane entre un point et son plus proche voisin, en unités COLMAP (la reconstruction n’a pas d’échelle réelle). Plus elle est petite, plus le nuage est dense.

- **Même forme.** Les deux éponges ont la même étendue (environ 1,8 × 2,4 × 5,3 unités) et environ 90 % des points de chaque nuage ont un voisin dans l’autre à moins de 0,088 unité.
- **Plus de points avec masque.** Après filtrage, la méthode avec masque donne 25 % de points en plus, avec un nuage un peu plus dense. La détection avec masque utilise aussi des réglages plus généreux (10 000 points par image au lieu de 6 000, images de 4 000 px au lieu de 2 000) : une partie du gain peut venir de ces réglages.
- **Le filtre reste utile.** Même avec masque, 26 % des points triangulés (1 206) sont retirés par le filtre de couleur.
- **Limites.** La méthode avec masque dépend de la méthode sans masque pour les positions des caméras, les seuils de couleur sont réglés à la main, et les nuages sont épars (pas de reconstruction dense).

## Contenu du dépôt

```
index.html   page de résultats (publiée avec GitHub Pages)
gifs/        animations 360° des nuages de points
img/         exemple photo + masque, captures CloudCompare
```

## Outils utilisés

Python 3, `pycolmap`, OpenCV, NumPy, SciPy, Matplotlib, Pillow, CloudCompare.

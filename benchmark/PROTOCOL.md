# Protocole benchmark Unity / Godot

## Conditions contrôlées
- Même appareil, OS, résolution, orientation, fréquence d'écran et mode énergie.
- Assets sources partagés sous `assets/shared/`; mêmes meshes, textures, éclairage et budget de triangles/draw calls.
- Échauffement de 120 secondes avant chaque capture.
- Au moins 3 exécutions par configuration; publier médiane et écart-type.
- Mesurer en mode normal, économie d'énergie et après échauffement thermique.
- Conserver les CSV bruts dans `benchmark/raw/`.

## Parcours automatique MU-BENCH-01
1. Lancement à froid, attente scène prête; mesurer temps de chargement.
2. Attendre 120 s.
3. Avancer 20 s, tourner 360°, courir 20 s sur trajet balisé.
4. Basculer troisième personne/isométrique 10 fois.
5. Effectuer zoom et pan pendant 20 s.
6. Placer 20 pièces, tourner chaque pièce d'un quart de tour, supprimer 5 pièces.
7. Sauvegarder, quitter, relancer et restaurer.
8. Rejouer en mode économie d'énergie et sur appareil thermiquement stabilisé.

Le parcours est déclenché par un script de test et des points de passage, pas par un opérateur.

## Mesures communes
FPS, temps frame CPU/GPU, draw calls, mémoire max, chargement froid/chaud, taille APK/AAB et IPA, taux de frames au-dessus de la cible, température et consommation si instrument disponible. Unity Profiler/Frame Debugger et Xcode Instruments/Android Studio Profiler/Perfetto; Godot Profiler/Monitors et outils natifs équivalents.

## Score
Chaque dimension reçoit une note de 0 à 5. Total sur 100 = somme(note × poids) / 5. Une note de 5 sur 5 dans une dimension représente le maximum de cette dimension; un total de 5/100 n'est pas une note de 5. Pondérations : performance 30, construction 15, visuel 10, commandes 10, réseau/sécurité 10, pipeline mobile 10, productivité 5, sauvegarde 5, taille/consommation 5.

## Productivité et builds
Journaliser par fonctionnalité la durée d'implémentation, débogage et intégration. Compiler Android (APK de test et AAB release) et iOS (archive/IPA via Xcode sur macOS); noter taille compressée et non compressée. Un build iOS ne peut pas être produit sur un hôte non macOS.

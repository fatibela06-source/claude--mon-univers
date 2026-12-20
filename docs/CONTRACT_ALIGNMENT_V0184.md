# V0.1.8.4 — Contrats multiplateformes (candidate)

## Corrections apportées
1. Unity Runtime asmdef référence explicitement `UnityEngine.UI`; EditMode asmdef
   repasse à `overrideReferences=false` tout en conservant `TestAssemblies`.
2. Format de sauvegarde canonique v4 pour les deux moteurs :
   `schemaVersion`, `cellSize`, `items[]`, `pieceId`, `gridPosition[3]`,
   `scaleMultiplier[3]`, `quarterTurns`. Godot normalise v1/v2/v3 vers v4;
   Unity conserve ses migrations v1/v2/v3 vers v4. Les deux moteurs appliquent
   la même règle de migration à l'ancien `worldScale` v3 (neutralisé), tandis
   que le `scaleMultiplier` v3 de Godot est conservé. Une fixture v4 commune est
   consommée par les tests Godot et Unity.
3. Godot physical keys : W/A/S/D physiques, correspondant aux positions Z/Q/S/D
   sur AZERTY et W/A/S/D sur QWERTY; les flèches restent disponibles.
4. Le libellé de rotation n'annonce plus une direction horaire commune.
   Les `quarterTurns` sont des pas positifs autour de Y natifs à chaque moteur.
   Le catalogue documente la différence d'interprétation vue du dessus et
   l'obligation de convertir le signe Z à la frontière d'import/export si les
   mêmes plans doivent être rendus sans miroir.
5. Godot : origine des pièces au niveau de base; le validateur de grille est
   branché au placement et les cellules d'empreinte sont prises en compte;
   placement par raycast depuis la position d'écran; le noeud de sauvegarde est
   ajouté à l'arbre.
6. Unity : placement valide toutes les cellules de l'empreinte; ghost en alpha
   transparent; géométrie enfant centrée au-dessus de l'origine de base.
7. Tests de contrat : fixture v4 partagée; smoke Godot dédié à la normalisation
   v4; NUnit Unity dédié à la lecture de la fixture.

## Ce qui reste à vérifier
- La référence `UnityEngine.UI` doit être confirmée par compilation Unity 2022.3.
- NUnit et les tests EditMode doivent être confirmés à l'ouverture de l'éditeur.
- Les tests Godot headless doivent réellement s'exécuter sous Godot 4.3.
- Le test croisé vérifie la lecture de la même fixture par les deux moteurs;
  il ne simule pas encore un fichier écrit par Unity puis lu par Godot et
  inversement. Cela nécessite d'exécuter les deux moteurs dans le même job
  CI et de faire circuler un fichier de sortie.
- Le signe Z n'est pas automatiquement inversé à l'import/export dans cette
  candidate; le contrat le documente explicitement, ce qui évite de masquer
  le miroir, mais une conversion géométrique effective reste un travail distinct.

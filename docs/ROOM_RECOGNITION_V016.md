# V0.1.6 — Détection des pièces et activités contextuelles

## Objectif
Transformer le plan de construction en espaces identifiés, sans imposer de plan
de maison prédéfini. Le détecteur travaille sur les cellules de plancher et les
frontières bloquées par les murs/portes.

## Contrat fonctionnel
- Détection par composantes connexes (flood-fill) sur la grille X/Z, séparément
  pour chaque niveau Y.
- Les murs bloquent le passage entre deux cellules adjacentes.
- Une porte fermée bloque la connectivité; une porte ouverte la rétablit.
- Chaque pièce expose un identifiant déterministe, un étage, ses cellules,
  son aire et sa boîte englobante.
- Les objets présents peuvent suggérer une catégorie et des activités.
  La catégorie est descriptive et facultative; elle ne limite jamais la
  construction ni l'utilisation des objets.
- Les identifiants sont stables tant que le composant connecté conserve sa
  cellule minimale. Une modification du plan peut légitimement changer l'ID.

## Activités prototypes
Canapé/chaise → s'asseoir; ordinateur → utiliser l'ordinateur; cuisinière →
cuisiner; plante/plate-bande → jardiner; borne d'arcade → jouer; établi →
fabriquer; lit → se reposer. Les activités sont des possibilités contextuelles,
pas des comportements automatiques.

## Limites connues
Ce détecteur est une première approximation sur grille. Il ne valide pas encore
la fermeture architecturale complète (toutes les arêtes périphériques), les
ouvertures complexes, les demi-murs, les murs diagonaux, les escaliers entre
étages, ni la navigation physique de l'avatar. Les cellules de plancher
connectées sans frontière bloquée forment une seule zone. Les scripts Unity et
Godot sont des implémentations de référence non compilées dans cette livraison.

## Intégration requise
1. Construire les cellules de plancher à partir des pièces sauvegardées.
2. Convertir murs et portes en frontières canoniques entre cellules.
3. Recalculer les pièces après une modification architecturale ou d'état de porte.
4. Associer les objets interactifs à leurs cellules.
5. Afficher une étiquette de pièce facultative et les interactions disponibles
   dans le menu contextuel mobile.
6. Ne jamais lancer une activité sans action explicite du joueur.

## Critères d'acceptation
- Deux zones séparées par un mur donnent deux pièces.
- Une porte ouverte connecte deux zones; fermée, elle les sépare.
- Les étages ne sont pas fusionnés.
- Les IDs sont déterministes pour un plan inchangé.
- La classification ne bloque jamais une activité ou un objet.
- Les activités ne s'activent que sur interaction explicite.

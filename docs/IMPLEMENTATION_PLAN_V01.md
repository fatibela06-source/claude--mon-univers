# MON UNIVERS V0.1 — Plan d'implémentation détaillé

## Décisions
- Benchmark Unity/Godot avant choix définitif.
- Cibles Android et iOS.
- Priorité équilibrée : qualité visuelle, fluidité, fonctions essentielles.

## Sprint 0 — Référence commune (à réaliser)
1. Utiliser la même échelle de scène : terrain 48 × 42 unités, deux maisons, place, jardin, six arbres.
2. Même avatar capsule, vitesse cible 5 unités/s.
3. Caméra troisième personne et caméra isométrique.
4. Contrôles clavier pour développement et joystick tactile pour mobile.
5. Placement d'un bloc, rotation par quart de tour, sauvegarde JSON locale.
6. Export Android et iOS lorsque les SDK et certificats sont configurés.

## Sprint 1 — Comparaison moteur
Mesurer sur les mêmes appareils : FPS médian et 1% low, temps de démarrage, mémoire, taille installée, autonomie sur scénario de 10 minutes, temps d'implémentation, stabilité et qualité des contrôles tactiles.

## Sprint 2 — Construction utilisable
Remplacer le bloc de démonstration par des pièces paramétriques : fondation, mur, porte, fenêtre, sol, toit et meuble. Ajouter aperçu fantôme, accrochage optionnel, sélection, déplacement, rotation, suppression, annuler/rétablir.

## Sprint 3 — Persistance et multi-client
Définir un schéma de construction versionné. Introduire API et serveur autoritaire avant toute économie ou progression. Synchroniser les changements validés et vérifier les permissions côté serveur.

## Sprint 4 — Visite avec consentement
États : approche, sonnerie, notification, déplacement vers la porte, décision, entrée autorisée, visite active, visite terminée. Aucun état ne doit permettre d'entrer sans autorisation explicite du propriétaire.

## Critères de benchmark
- Scène strictement identique en contenu et dimensions.
- Trois exécutions par appareil et moteur.
- Mesures après échauffement de 2 minutes.
- Conserver les journaux et versions de build.
- Ne pas choisir un moteur à partir d'une seule capture FPS.

## Limites du prototype courant
La scène Godot est un greybox local : pas de réseau, pas de comptes, pas de validation parentale, pas de construction libre complète, pas d'export mobile testé. Ces fonctions sont des jalons ultérieurs et ne doivent pas être présentées comme déjà réalisées.

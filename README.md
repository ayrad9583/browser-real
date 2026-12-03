# NEXUS SEARCH — V1

Moteur de recherche expérimental avec son propre crawler et son propre index SQLite FTS5.
Aucun résultat n'est demandé à Google, Bing, Brave ou à un autre moteur.

## Lancer localement

Python 3.11 recommandé.

```bash
pip install -r requirements.txt
python app.py
```

Puis ouvrir l'adresse locale affichée dans le terminal.

## Déploiement Render

1. Créer un dépôt GitHub et y téléverser tous les fichiers de ce dossier.
2. Dans Render, choisir **New + → Blueprint** et sélectionner le dépôt.
3. Render lit `render.yaml`, installe les dépendances et démarre l'application.
4. Le disque persistant `/var/data` conserve l'index SQLite entre les redémarrages.

## Utilisation

- Dans « Ajouter des sites », saisir des URL publiques, une par ligne.
- Le robot commence à ces adresses et suit les liens HTML du même domaine.
- Il respecte `robots.txt`, limite chaque exploration à 30 pages et attend entre les requêtes.
- Chercher ensuite dans les pages effectivement indexées.

## Limites de cette V1

- Ce n'est pas encore un index de tout Internet : il ne connaît que les pages explorées.
- Le robot n'indexe que le HTML public, pas les contenus derrière une connexion.
- Pas encore de recherche d'images, vidéos ou actualités.
- Un disque Render persistant est nécessaire pour garder l'index.
- Pour la confidentialité complète, il faut aussi configurer les journaux de l'hébergeur et le domaine/HTTPS. NEXUS ne stocke pas les requêtes dans sa base, mais l'hébergeur peut conserver des journaux techniques.

## Règles de sécurité du crawler

NEXUS n'explore que les domaines fournis comme points de départ, suit `robots.txt`, limite la taille des pages, applique un délai entre les requêtes et n'exécute pas le JavaScript des sites.

# NEXUS SEARCH — V1.1

Moteur de recherche expérimental avec son propre crawler et son propre index SQLite FTS5. Les requêtes ne sont pas transmises à Google, Bing, Brave ou à un autre moteur.

## Lancer localement

Python 3.11 recommandé.

```bash
pip install -r requirements.txt
python app.py
```

## Déployer sur Render sans Blueprint

1. Dans Render, choisir **New + → Web Service** (pas Blueprint).
2. Connecter ce dépôt GitHub.
3. Runtime : **Python 3**.
4. Build Command : `pip install -r requirements.txt`.
5. Start Command : `python app.py`.
6. Ajouter la variable d'environnement `NEXUS_DATA_DIR` = `/var/data`.
7. Dans **Disks**, ajouter un disque persistant monté sur `/var/data` (1 GB).
8. Déployer. Render fournit une URL HTTPS.

La disponibilité et le prix des disques persistants dépendent de l'offre Render. Sans disque persistant, la base de recherche peut être perdue lors d'un redéploiement.

## Utilisation

Dans l'application, saisir des adresses de sites publics (une par ligne), puis lancer l'exploration. Le robot suit les liens HTML du domaine de départ, respecte `robots.txt`, limite chaque exploration à 30 pages et attend entre les requêtes. Les recherches portent uniquement sur les pages déjà indexées.

## Limites

- L'index n'est pas l'ensemble d'Internet : il contient seulement les pages visitées par NEXUS.
- Seules les pages HTML publiques sont prises en charge.
- Pas encore de recherche d'images, vidéos ou actualités.
- NEXUS ne stocke pas les requêtes dans sa base. L'hébergeur peut toutefois conserver des journaux techniques.

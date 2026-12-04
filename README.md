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

## NEXUS VPN privé — guide de préparation (WireGuard)

Cette partie décrit les prérequis pour un VPN personnel utilisé uniquement sur tes propres appareils et sur des réseaux où tu as l'autorisation de l'utiliser. **Ce VPN ne doit pas servir à contourner CIRA, un filtrage scolaire, une restriction d'administrateur ou les règles d'un réseau.** Si un réseau bloque NEXUS ou WireGuard, demande l'autorisation à son administrateur.

### Matériel nécessaire

- Un ordinateur Windows 11 64 bits que tu es autorisé à administrer.
- Une connexion Internet stable.
- L'autorisation du propriétaire/administrateur du routeur si une configuration réseau est nécessaire.
- Un Chromebook sur lequel l'utilisation d'un client VPN est autorisée. Si Linux ou l'installation d'applications est bloqué par l'administrateur, ne tente pas de contourner cette restriction.

### Préparer Windows

1. Télécharge WireGuard uniquement depuis le site officiel : https://www.wireguard.com/install/
2. Installe l'application avec l'autorisation de l'administrateur de l'ordinateur.
3. Ouvre WireGuard et vérifie que l'application démarre correctement.
4. N'importe aucune configuration trouvée au hasard sur Internet. La création et l'activation d'un serveur nécessitent une configuration adaptée à ton réseau et l'autorisation de l'administrateur du routeur.
5. Garde l'ordinateur allumé et connecté lorsque tu souhaites qu'il fournisse un service sur ton réseau.

### Préparer le Chromebook

1. Vérifie auprès de l'administrateur que l'utilisation d'un VPN est autorisée.
2. N'essaie pas d'installer un client ou de modifier les paramètres réseau si l'appareil est administré et que ces fonctions sont bloquées.
3. Ne partage jamais de clé privée, de fichier de configuration WireGuard complet ou de code QR de connexion.

### Sécurité et limites

- Un VPN chiffre le trajet entre l'appareil et le serveur VPN ; il ne rend pas toute navigation anonyme et ne remplace pas HTTPS.
- Le serveur Windows doit rester allumé, connecté et protégé par les mises à jour et un compte sécurisé.
- L'accès depuis l'extérieur peut demander des réglages du routeur et du fournisseur Internet. Ne modifie pas ces réglages sans l'autorisation du propriétaire du réseau.
- Render héberge l'application NEXUS, mais ne peut pas installer ni démarrer WireGuard sur ton PC Windows.
- Le VPN n'est pas encore configuré ou actif simplement parce que cette section apparaît dans NEXUS.
- Ce VPN ne garantit pas l'accès à un service bloqué par CIRA ou par les règles d'un réseau.


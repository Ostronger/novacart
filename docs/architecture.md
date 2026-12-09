# Architecture technique — NovaCart

[Architecture NovaCart](docs/architecture.png)

L'application Flask appartient aux réseaux public_net et private_net.

En production, seul Nginx publie un port sur la machine hôte.

## 1. Stack technique

- Application : Python Flask
- Base de données : PostgreSQL 15
- Cache : Redis
- Reverse proxy : Nginx
- Conteneurisation : Docker
- Orchestration : Docker Compose
- Gestion de versions : GitHub

## 2. Services et ports

| Service | Nom Docker Compose | Port interne |
|---|---|---|
| Nginx | proxy | 80 |
| Flask | app | 8000 |
| PostgreSQL | db | 5432 |
| Redis | cache | 6379 |

L'application Flask doit écouter sur `0.0.0.0:8000`.

En production, seul Nginx expose un port sur la machine hôte.

## 3. Réseaux Docker

- `public_net` : proxy et app.
- `private_net` : app, db et cache.

Les communications entre les services utilisent leurs noms Docker Compose comme noms DNS.

## 4. Variables d'environnement

| Variable | Valeur |
|---|---|
| APP_PORT | 8000 |
| DB_HOST | db |
| DB_PORT | 5432 |
| DB_NAME | novacart |
| DB_USER | novacart_user |
| DB_PASSWORD | Configuration locale |
| REDIS_HOST | cache |
| REDIS_PORT | 6379 |
| PROXY_PORT | 80 |

En production, l'application doit également pouvoir lire le mot de passe PostgreSQL depuis un fichier dont le chemin est fourni par `DB_PASSWORD_FILE`.

## 5. Routes de l'application

| Méthode | Route | Description |
|---|---|---|
| GET | / | Page d'accueil |
| GET | /health | Vérification de l'état de santé |
| GET | /products | Lecture des produits avec utilisation du cache Redis |
| POST | /products | Création d'un produit et invalidation du cache |

La route `/health` retourne un statut HTTP 200 lorsque l'application et ses dépendances sont opérationnelles, sinon un statut HTTP 503.

## 6. Modèle de données

Table `products` :

| Champ | Type |
|---|---|
| id | SERIAL PRIMARY KEY |
| name | VARCHAR(255) NOT NULL |
| price | NUMERIC(10,2) NOT NULL |

## 7. Persistance

Les données PostgreSQL sont conservées dans un volume nommé `postgres_data`.

## 8. Sécurité

- Aucun secret dans Git.
- Images Docker avec versions explicites.
- Application exécutée avec un utilisateur non root.
- Secrets Docker Compose en production.
- Aucun port interne publié en production.
- Build multi-stage pour au moins une image.
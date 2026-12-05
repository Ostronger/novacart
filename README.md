# NovaCart

Projet de fin de module — Conteneurisation et déploiement automatisé avec Docker.

## Objectif

Conteneuriser une application web composée de quatre services, afin de garantir la reproductibilité des environnements, la persistance des données, la sécurité et la simplicité du déploiement.

L'application NovaCart permet de créer et de consulter des produits à travers une API REST. Elle sert de support à la démonstration d'une infrastructure conteneurisée.

## Technologies

- Python 3.12
- Flask
- Gunicorn
- PostgreSQL 15.20
- Redis 7.4.12
- Nginx
- Docker
- Docker Compose
- GitHub

## Architecture

L'application Flask appartient aux réseaux public_net et private_net.

En production, seul Nginx publie un port sur la machine hôte.

## Organisation du projet

```text
novacart/
├── app/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── requirements.txt
│   └── src/
│       ├── app.py
│       ├── config.py
│       ├── database.py
│       └── cache.py
├── proxy/
│   ├── Dockerfile
│   └── nginx.conf
├── cache/
├── db/
├── docs/
├── secrets/
├── docker-compose.yml
├── docker-compose.override.yml
├── docker-compose.prod.yml
├── .env.example
├── .gitignore
├── .gitattributes
├── test.sh
└── README.md
```

## Prérequis

- Docker Engine 24 ou supérieur
- Docker Compose v2 compatible avec l'option --wait
- Git
- Bash et curl pour les tests automatisés
- Git Bash ou WSL sous Windows

Vérification :

```bash
docker --version
docker compose version
git --version
curl --version
```

## Installation

Cloner le dépôt GitHub et accéder au dossier du projet.

Créer le fichier de configuration local :

```bash
cp .env.example .env
```

Renseigner un mot de passe PostgreSQL dans la variable DB_PASSWORD du fichier .env.

Les variables d'environnement doivent correspondre à la configuration définie dans .env.example.

Ne jamais enregistrer le fichier .env dans Git.

## Environnement de développement

Démarrer les services :

```bash
docker compose up -d --build --wait
```

Vérifier leur état :

```bash
docker compose ps
```

L'application est accessible via :

- http://localhost
- http://localhost:8000 (accès direct pour le développement)

Le code source Flask est monté dans le conteneur afin de faciliter les modifications locales.

## Environnement de production

Arrêter l'environnement de développement avant de démarrer la production :

```bash
docker compose down
```

Créer le fichier :

```text
secrets/db_password.txt
```

Ce fichier doit uniquement contenir le mot de passe PostgreSQL.

Si le volume PostgreSQL existe déjà, utiliser le mot de passe correspondant à son initialisation.

Démarrer la production :

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.prod.yml \
  up -d --build --wait
```

Vérifier les services :

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.prod.yml \
  ps
```

En production :

- Seul Nginx publie le port 80.
- Le code source est intégré à l'image Docker.
- Flask est exécuté avec un utilisateur non-root.
- Le mot de passe PostgreSQL est transmis par un secret Docker Compose.
- Les services utilisent la politique de redémarrage unless-stopped.
- Les ressources CPU et mémoire sont limitées.

## API REST

| Méthode | Route | Description |
|---------|-------|-------------|
| GET | / | Accueil de l'application |
| GET | /health | Vérification de l'état des services |
| GET | /products | Consultation des produits |
| POST | /products | Création d'un produit |

### Vérifier l'état de santé

```bash
curl http://localhost/health
```

### Consulter les produits

```bash
curl http://localhost/products
```

### Créer un produit

```bash
curl -X POST http://localhost/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Clavier mecanique","price":49.99}'
```

## Fonctionnement du cache Redis

Lors de la consultation des produits, Flask vérifie leur présence dans Redis.

- Cache HIT : les produits sont récupérés depuis Redis.
- Cache MISS : les produits sont récupérés depuis PostgreSQL puis enregistrés dans Redis.

La durée de vie du cache est fixée à 60 secondes.

Lorsqu'un produit est créé, le cache est invalidé afin que la prochaine consultation récupère les données actualisées.

## Persistance des données

Les données PostgreSQL sont stockées dans un volume Docker nommé postgres_data.

Les données sont conservées après la suppression et la recréation des conteneurs.

```bash
docker compose down
docker compose up -d --wait
```

Attention : l'option down -v supprime également les volumes et les données associées.

## Tests automatisés

Le fichier test.sh permet de vérifier automatiquement :

1. Le démarrage des quatre services.
2. L'accessibilité de la page d'accueil.
3. Le fonctionnement de la route /health.
4. La création d'un produit.
5. Le fonctionnement du cache Redis.
6. L'écriture dans PostgreSQL.
7. La persistance des données.
8. L'état final des conteneurs.

Depuis l'environnement de développement :

```bash
bash test.sh
```

Le script arrête automatiquement les conteneurs à la fin de son exécution tout en conservant les volumes.

Chaque exécution ajoute un produit de test dans PostgreSQL.

Résultat obtenu : ALL TESTS PASSED.

## Supervision et journalisation

La supervision repose sur les healthchecks Docker, les logs centralisés de Docker Compose et les statistiques des conteneurs.

Afficher l'état des services :

```bash
docker compose ps
```

Consulter les logs :

```bash
docker compose logs
```

Suivre les logs en temps réel :

```bash
docker compose logs -f
```

Consulter les logs de Flask :

```bash
docker compose logs --tail=50 app
```

Surveiller les ressources :

```bash
docker compose stats --no-stream
```

### Limites de ressources en production

| Service | RAM maximale | CPU maximal |
|---------|--------------|-------------|
| Nginx | 128 Mio | 0.5 |
| Flask | 512 Mio | 1.0 |
| PostgreSQL | 512 Mio | 1.0 |
| Redis | 256 Mio | 0.5 |

## Choix techniques

- Flask : développement d'une API REST légère.
- Gunicorn : serveur WSGI utilisé pour exécuter Flask.
- PostgreSQL : stockage persistant des produits.
- Redis : mise en cache des données.
- Nginx : point d'entrée de l'infrastructure.
- Docker Compose : orchestration des services.
- Build multi-stage : séparation de la préparation des dépendances et de l'environnement d'exécution.
- Utilisateur non-root : réduction des privilèges de l'application.
- Secrets Docker Compose : transmission du mot de passe par fichier en production.

## Difficultés rencontrées

### Healthcheck Nginx

Le nom localhost était résolu en IPv6 alors que Nginx écoutait en IPv4.

Solution : utilisation de 127.0.0.1 dans le healthcheck.

### Variables d'environnement

Des variables d'environnement provenant d'un autre projet écrasaient celles du fichier .env.

Solution : suppression des variables conflictuelles de la session du terminal et vérification de la configuration effective de Docker Compose.

### Permissions de l'utilisateur non-root

La compilation Python avec compileall nécessitait une permission d'écriture dans le dossier applicatif.

Solution : validation de la syntaxe Python sans création de fichiers compilés.

### Initialisation PostgreSQL

PostgreSQL ne pouvait pas initialiser une nouvelle base lorsque DB_PASSWORD était vide.

Solution : définition d'un mot de passe local dans le fichier .env.

### Compatibilité Windows et Linux

Les fins de ligne CRLF peuvent provoquer des erreurs lors de l'exécution des scripts Bash.

Solution : configuration des fichiers Shell en LF dans .gitattributes.

## Arrêt de l'infrastructure

Développement :

```bash
docker compose down
```

Production :

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.prod.yml \
  down
```

Les volumes PostgreSQL sont conservés.

## Documentation

- [Architecture et contrat technique](docs/architecture.md)
- [Journal technique](docs/journal-technique.md)
- [Résultats des tests](docs/resultats-tests.md)

## Sources et documentation officielle

- https://docs.docker.com/
- https://docs.docker.com/compose/
- https://docs.docker.com/build/building/multi-stage/
- https://flask.palletsprojects.com/
- https://docs.gunicorn.org/
- https://www.postgresql.org/docs/15/
- https://www.psycopg.org/docs/
- https://redis.io/docs/
- https://nginx.org/en/docs/

## Équipe

- Membre 1 : Infrastructure, orchestration et sécurité.
- Membre 2 : Application, tests et supervision.

## État du projet

Application fonctionnelle en développement et en production.

Tests d'intégration, persistance PostgreSQL, cache Redis, healthchecks et lecture des secrets Docker validés localement.

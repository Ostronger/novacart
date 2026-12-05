## Construction de l'image Nginx

### 1. Télécharger l'image officielle

```bash
docker pull nginx:1.31.10-alpine-slim
```

Objectif : récupérer une image Nginx légère
avec une version précise.

### 2. Construire notre image personnalisée

```bash
docker build -t novacart-proxy:1.0 ./proxy
```

Explications :
- -t : définir le nom et le tag de l'image.
- ./proxy : contexte de construction.
- -f : préciser le chemin du Dockerfile si nécessaire.

```bash
docker images novacart-proxy
```
Construction de de l'magime Nginx validé poids 30.2MB

### Verifier la présence de curl
```bash
docker run --rm novacart-proxy:1.0 curl --version
```

*tentative 1 :* /docker-entrypoint.sh: exec: line 47: curl: not found

On vérifie si wget est présent dans l'image Nginx alpine-slim

```bash
docker run --rm novacart-proxy:1.0 wget --help
```
on va utiliser c'est option :
- --spider        Only check URL existence: $? is 0 if exists
-  -q              Quiet

Option	Utilité
--spider	Vérifie l'accessibilité d'une URL sans télécharger son contenu.
-q	Mode silencieux, évite les affichages inutiles.

### verifier le fichier YAML

```bash
docker compose config --quiet
```
--quiet permet d'afficher uniquement les erreurs éventuelles 

### démarrer PostgreSQL et Redis

```bash
docker compose up -d db cache
```
detached mode "-d" permet de faire tourner en arrière plan donc terminal disponible 

### connaitre l'état de db et de postgre(healthy)
```bash
docker compose ps
```
NAME               IMAGE                COMMAND                  SERVICE   CREATED          STATUS                    PORTS
novacart-cache-1   redis:7-alpine       "docker-entrypoint.s…"   cache     53 seconds ago   Up 52 seconds (healthy)   
novacart-db-1      postgres:15-alpine   "docker-entrypoint.s…"   db        53 seconds ago   Up 52 seconds (healthy)   

docker network ls

docker volume ls

docker network inspect novacart_private_net
Test de pertinence du volumes 
docker compose exec db psql -U novacart_user -d novacart

Élément	Signification
docker compose exec	Exécuter une commande dans un conteneur déjà démarré.
db	Nom du service PostgreSQL.
psql	Client PostgreSQL en ligne de commande.
-U	Utilisateur de la base de données.
-d	Nom de la base de données.

psql (15.20)
Type "help" for help.

novacart=# CREATE TABLE test_persistence (
    id SERIAL PRIMARY KEY,
    message VARCHAR(100)
);

INSERT INTO test_persistence (message)
VALUES ('NovaCart - Test de persistance');

SELECT * FROM test_persistence;

docker compose stop db

docker compose rm -f db
-f vaut force donc san demander permission

docker compose ps -a
-a permet d'afficher tous les conteneurs, y compris ceux qui sont arrêtés.

docker volume ls
ici on confirme que le volume postgres_data existe toujours, ce qui permet de persister les données de PostgreSQL même après la suppression du conteneur.

docker compose up -d db

docker compose ps
on vérifie que le conteneur db est bien démarré et en état healthy.

docker compose exec db psql -U novacart_user -d novacart
SELECT * FROM test_persistence;

test valdidé :  id |            message             
----+--------------------------------
  1 | NovaCart - Test de persistance
(1 row)

DROP TABLE test_persistence;

docker compose -f docker-compose.yml -f docker-compose.prod.yml config

docker compose exec db postgres --version

docker compose exec cache redis-server --version

docker compose -p novacart-prod \
  -f docker-compose.yml \
  -f docker-compose.prod.yml \
  up -d db cache

docker compose -p novacart-prod \
  -f docker-compose.yml \
  -f docker-compose.prod.yml ps

docker compose -p novacart-prod \
  -f docker-compose.yml \
  -f docker-compose.prod.yml \
  exec db psql -h localhost -U novacart_user -d novacart -W

docker stats --no-stream novacart-prod-db-1 novacart-prod-cache-1


# Développement de l'application Flask

## 1. Organisation du code source

L'application a été divisée en quatre fichiers afin de séparer les responsabilités :

- app.py : routes HTTP et logique applicative.
- config.py : gestion des variables d'environnement et des secrets.
- database.py : connexion PostgreSQL et opérations SQL.
- cache.py : connexion Redis et gestion du cache.

Les dépendances Python sont définies dans requirements.txt.

## 2. Développement de l'API REST

Quatre routes ont été implémentées :

| Méthode | Route | Fonction |
|---------|-------|----------|
| GET | / | Accueil |
| GET | /health | Vérification de PostgreSQL et Redis |
| GET | /products | Consultation des produits |
| POST | /products | Création d'un produit |

La route /health retourne un statut HTTP 200 lorsque les dépendances sont disponibles et HTTP 503 en cas d'indisponibilité détectée.

## 3. Intégration de PostgreSQL

Création automatique de la table products :

```sql
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    price NUMERIC(10,2) NOT NULL
);
```

Les requêtes SQL utilisent des paramètres afin de limiter les risques d'injection SQL.

La persistance est assurée par le volume postgres_data.

## 4. Intégration de Redis

Redis permet de mettre en cache la liste des produits.

Fonctionnement :

- Cache MISS : récupération des produits depuis PostgreSQL.
- Cache HIT : récupération des produits depuis Redis.
- Création d'un produit : invalidation du cache.

Les tests ont confirmé le fonctionnement du cache et de son invalidation.

## 5. Construction de l'image Flask

Création d'un Dockerfile multi-stage basé sur Python 3.12 slim.

Objectifs :

- Séparer l'installation des dépendances de l'environnement d'exécution.
- Limiter la taille de l'image finale.
- Exécuter l'application avec un utilisateur non-root.
- Utiliser Gunicorn comme serveur WSGI.
- Installer curl pour le healthcheck.

Construction de l'image :

```bash
docker compose build app
```

Vérification de l'utilisateur :

```bash
docker compose exec app id
```

Résultat : exécution avec un utilisateur non-root, UID 999.

## 6. Difficultés rencontrées

### 6.1. Healthcheck Nginx

Problème :

Le healthcheck Nginx échouait alors que le serveur était accessible.

Cause :

La résolution de localhost utilisait l'adresse IPv6 ::1 alors que Nginx écoutait en IPv4.

Solution :

Remplacement de localhost par 127.0.0.1 dans le healthcheck du service proxy.

```text
http://127.0.0.1:80/health
```

Résultat : les quatre services sont passés à l'état healthy.

### 6.2. Conflit de variables d'environnement

Problème :

Des variables d'environnement provenant d'un autre projet écrasaient celles du fichier .env.

Solution sous PowerShell :

```powershell
Remove-Item Env:DB_USER -ErrorAction SilentlyContinue
Remove-Item Env:DB_NAME -ErrorAction SilentlyContinue
Remove-Item Env:DB_PASSWORD -ErrorAction SilentlyContinue
```

Solution sous Git Bash :

```bash
unset DB_USER DB_NAME DB_PASSWORD
```

Résultat : utilisation de la configuration NovaCart.

### 6.3. Initialisation de PostgreSQL

Problème :

PostgreSQL ne pouvait pas initialiser une nouvelle base avec un mot de passe vide.

Solution :

Configuration d'un mot de passe local dans le fichier .env.

Le fichier .env ne doit pas être enregistré dans Git.

### 6.4. Permissions de l'utilisateur non-root

Problème :

La compilation Python avec compileall nécessitait des permissions d'écriture dans le dossier applicatif.

Solution :

Vérification de la syntaxe Python sans génération de fichiers compilés.

Résultat : syntaxe des quatre fichiers Python validée.

### 6.5. Compatibilité Windows et Linux

Problème :

Git signalait une conversion des fins de ligne LF vers CRLF pour test.sh.

Solution :

Création du fichier .gitattributes :

```text
*.sh text eol=lf
```

Cette configuration permet de conserver des fins de ligne compatibles avec Bash sous Linux.

## 7. Tests automatisés

Création du script test.sh permettant de vérifier :

- Le démarrage des quatre services.
- L'accessibilité de l'application.
- Les healthchecks.
- La création d'un produit.
- Le fonctionnement du cache Redis.
- L'enregistrement dans PostgreSQL.
- La persistance après recréation des conteneurs.

Exécution :

```bash
bash test.sh
```

Les tests fonctionnels ont été validés localement.

## 8. Validation de la production

Démarrage de l'environnement de production :

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.prod.yml \
  up -d --build --wait --wait-timeout 120
```

Vérifications effectuées :

- Les quatre services sont healthy.
- Seul Nginx publie un port sur la machine hôte.
- Flask est exécuté avec un utilisateur non-root.
- Le mot de passe PostgreSQL est chargé depuis un secret.
- Les limites CPU et mémoire sont appliquées.
- La politique de redémarrage unless-stopped est active.
- Les données PostgreSQL sont conservées.

Le secret est chargé depuis :

```text
/run/secrets/db_password
```

Aucun mot de passe réel ne doit apparaître dans la documentation ou dans Git.

## 9. Supervision

Commandes utilisées :

```bash
docker compose ps
docker compose logs
docker stats --no-stream
```

Consommation mémoire observée en production :

| Service | Mémoire utilisée | Limite |
|---------|------------------|--------|
| Nginx | 13.92 Mio | 128 Mio |
| Flask | 47.64 Mio | 512 Mio |
| PostgreSQL | 22.92 Mio | 512 Mio |
| Redis | 9.746 Mio | 256 Mio |
| Total | 94.23 Mio | 1408 Mio |

Ces mesures correspondent à un instant donné, sans test de charge.

## 10. Conclusion

L'application NovaCart est fonctionnelle dans les environnements de développement et de production.

Les mécanismes de communication réseau, de persistance, de cache, de supervision et de sécurité applicative ont été validés localement.
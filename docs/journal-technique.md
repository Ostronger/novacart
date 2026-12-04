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
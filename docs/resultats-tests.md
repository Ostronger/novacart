
# NovaCart — Résultats des tests

## 1. Objectif

Valider le fonctionnement de l'application NovaCart et de son
infrastructure Docker dans les environnements de développement
et de production.

## 2. Environnement de test

- Système hôte : Windows
- Docker Desktop
- Docker Compose
- PowerShell et Git Bash
- Python 3.12
- PostgreSQL 15
- Redis 7
- Nginx
- Flask et Gunicorn

## 3. Résultats des tests fonctionnels

| ID | Test | Résultat attendu | Statut |
|----|------|-----------------|--------|
| T01 | Construction des images | Construction réussie | OK |
| T02 | Démarrage des services | 4 services healthy | OK |
| T03 | GET / | HTTP 200 | OK |
| T04 | GET /health | HTTP 200 | OK |
| T05 | POST /products | Création du produit | OK |
| T06 | GET /products | Lecture depuis PostgreSQL | OK |
| T07 | GET /products | Lecture depuis Redis | OK |
| T08 | Invalidation du cache | Données actualisées | OK |
| T09 | Vérification SQL | Produit présent en base | OK |
| T10 | Persistance | Données conservées après recréation | OK |

## 4. Tests de sécurité et de production

| ID | Test | Résultat attendu | Statut |
|----|------|-----------------|--------|
| T11 | Utilisateur Flask | Utilisateur non-root | OK |
| T12 | Secret PostgreSQL | Lecture depuis un fichier secret | OK |
| T13 | Mot de passe direct | Variable DB_PASSWORD absente dans Flask | OK |
| T14 | Exposition des ports | Seul Nginx est publié | OK |
| T15 | Accès direct à Flask | Port 8000 inaccessible depuis l'hôte | OK |
| T16 | Limites mémoire | Limites appliquées | OK |
| T17 | Limites CPU | Limites appliquées | OK |
| T18 | Politique de redémarrage | unless-stopped | OK |

## 5. Exécution des tests automatisés

Depuis Git Bash :

```bash
bash test.sh
```

Le script vérifie le démarrage de l'infrastructure, les routes
HTTP, le cache Redis, PostgreSQL et la persistance des données.

Les tests automatisés ont été exécutés avec succès.

Le script arrête les conteneurs en fin d'exécution sans supprimer
les volumes Docker.

## 6. Vérification de PostgreSQL

Commande utilisée :

```bash
docker compose exec db psql -U novacart_user -d novacart \
  -c "SELECT * FROM products;"
```

Exemple de données observées :

| id | name | price |
|----|------|-------|
| 1 | Clavier mecanique | 49.99 |
| 2 | Test NovaCart 1796426679 | 29.99 |

Les produits sont conservés après l'arrêt et la recréation
des conteneurs.

## 7. Vérification des secrets Docker

Résultat observé dans le conteneur Flask :

```text
Secret file: /run/secrets/db_password
Password loaded: True
Direct password present: False
```

Le mot de passe est chargé depuis le fichier secret sans être
affiché dans les résultats.

## 8. Supervision des ressources

### Développement

Consommation mémoire totale observée : 85.19 Mio.

### Production

| Service | CPU observé | RAM utilisée | Limite RAM | Limite CPU |
|---------|-------------|--------------|------------|------------|
| Nginx | 3.49 % | 13.92 Mio | 128 Mio | 0.5 |
| Flask | 0.43 % | 47.64 Mio | 512 Mio | 1.0 |
| PostgreSQL | 0.59 % | 22.92 Mio | 512 Mio | 1.0 |
| Redis | 0.75 % | 9.746 Mio | 256 Mio | 0.5 |

Consommation mémoire totale : 94.23 Mio.

Limite mémoire cumulée : 1408 Mio.

Ces valeurs sont des mesures ponctuelles et ne constituent
pas un test de charge.

## 9. Limites des tests

Les tests ont été réalisés localement.

Aucun test de charge intensif, audit de sécurité complet
ou test de disponibilité prolongée n'est couvert par ce rapport.

## 10. Conclusion

Les 18 vérifications fonctionnelles et techniques documentées
ont été validées localement.

L'application est opérationnelle en développement et en production.

La communication entre les services, la persistance des données,
le cache Redis, les secrets Docker et les limites de ressources
ont été vérifiés.

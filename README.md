# AmbuLink – ING-06
## API de suivi de position des ambulances

### 1. Présentation

Ce projet répond au test technique du sujet ING-06 : un fichier **Docker Compose** pour une API simple et une base de données, accompagné d'un **plan de déploiement d'une page**.

J'ai réalisé une petite API REST qui enregistre et consulte les positions GPS des ambulances. Elle utilise PostgreSQL pour le stockage et se lance avec une seule commande Docker Compose.

**Contenu du rendu :**

- `docker-compose.yml` : lance l'API et PostgreSQL.
- `docs/deployment-plan.md` : plan de déploiement (environnements, mise à l'échelle, supervision, sauvegardes).
- `tests/load-test.js` : test de charge k6 avec 50 ambulances simulées.

Cette version est la version finale du test. Elle fonctionne en local. Les limites connues sont décrites dans la section 10.

### 2. Technologies utilisées

- **Python / FastAPI :** API REST.
- **PostgreSQL 16 :** stockage des positions GPS.
- **Docker et Docker Compose :** image de l'API et lancement des deux services.
- **k6 :** test de charge.

### 3. Architecture

```text
Client ──► API FastAPI (port 8000) ──► PostgreSQL (port 5432, réseau interne)
                                          │
                                   volume postgres_data
```

- **API :** reçoit les requêtes, valide les données et communique avec PostgreSQL.
- **Base de données :** stocke les positions. Son port n'est pas publié sur la machine : seule l'API peut l'atteindre, grâce au réseau Docker interne.
- **Volume nommé `postgres_data` :** conserve les données quand les conteneurs sont arrêtés ou recréés.

### 4. Structure du projet

```text
ambulink-ing06/
├── api/
│   ├── app/
│   │   └── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── docs/
│   └── deployment-plan.md
├── tests/
│   └── load-test.js
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

### 5. Lancement du projet

**Prérequis :** Git, Docker et Docker Compose (Docker Desktop sous Windows ou macOS).

**Étape 1 : cloner le dépôt.**

```bash
git clone https://github.com/bahaell/ambulink-ing06.git
cd ambulink-ing06
```

**Étape 2 : créer le fichier `.env`** à partir de l'exemple. Ce fichier contient les paramètres PostgreSQL et n'est pas versionné.

```bash
# Linux / macOS
cp .env.example .env
```

```powershell
# Windows PowerShell
Copy-Item .env.example .env
```

**Étape 3 : construire et démarrer les services.**

```bash
docker compose up --build -d
```

**Étape 4 : vérifier l'état des conteneurs.**

```bash
docker compose ps
```

Les deux services ont un healthcheck et doivent passer à l'état `healthy` :

- PostgreSQL vérifie qu'il accepte les connexions.
- L'API appelle son endpoint `/health`, qui teste aussi la connexion à PostgreSQL.

**Étape 5 : tester l'API.** La documentation interactive est disponible sur http://localhost:8000/docs. On peut aussi utiliser `curl` :

```bash
curl -X POST http://localhost:8000/ambulances/AMB-001/location \
  -H "Content-Type: application/json" \
  -d '{"latitude": 36.8065, "longitude": 10.1815}'

curl http://localhost:8000/ambulances/AMB-001/location
```

**Arrêter les services :**

```bash
docker compose down        # arrête les conteneurs, garde les données
docker compose down -v     # supprime aussi le volume : les données sont perdues
```

### 6. Endpoints disponibles

| Méthode | Endpoint | Description |
|---|---|---|
| GET | `/health` | État de l'API et de la connexion à la base |
| POST | `/ambulances/{ambulance_id}/location` | Enregistrer une nouvelle position |
| GET | `/ambulances/{ambulance_id}/location` | Lire la dernière position enregistrée |

**Corps de la requête POST :**

```json
{
  "latitude": 36.8065,
  "longitude": 10.1815
}
```

**Règles de validation :**

- `latitude` entre -90 et 90, `longitude` entre -180 et 180.
- `ambulance_id` : 1 à 50 caractères, avec des lettres, des chiffres, `_` ou `-` (exemple : `AMB-001`).

**Codes de réponse :** `200` succès, `404` aucune position pour cette ambulance, `422` données invalides, `500` erreur d'enregistrement, `503` base indisponible (sur `/health`).

La date et l'heure de chaque position sont enregistrées automatiquement (UTC).

### 7. Choix techniques

- **Ordre de démarrage :** `depends_on` avec `service_healthy` démarre l'API seulement quand PostgreSQL est prêt.
- **Healthcheck de l'API :** il détecte une API bloquée ou une base inaccessible.
- **Configuration :** les identifiants PostgreSQL viennent de variables d'environnement. Le fichier `.env` est ignoré par Git et `.env.example` sert de modèle.
- **Dockerfile :** image `python:3.12-slim`. Le fichier `requirements.txt` est copié avant le code pour profiter du cache des couches Docker. L'API tourne avec un **utilisateur non-root** (`appuser`).
- **Sécurité de l'API :** requêtes SQL paramétrées (pas d'injection SQL), validation Pydantic, transaction avec `rollback` en cas d'erreur.
- **Base de données :** la table `ambulance_locations` est créée au démarrage de l'API. Un index sur `(ambulance_id, recorded_at DESC, id DESC)` retrouve rapidement la dernière position d'une ambulance.

### 8. Test de charge avec k6

Le test simule des ambulances qui envoient leur position. Chaque utilisateur virtuel (VU) représente une ambulance (`AMB-1`, `AMB-2`, …).

**Configuration :** 50 ambulances simulées pendant 30 secondes, une position toutes les 3 secondes chacune. Seuils : erreurs < 1 % et p95 < 1 seconde.

**Résultats obtenus :**

| Indicateur | Résultat |
|---|---:|
| Ambulances simulées | 50 |
| Requêtes envoyées | 500 |
| Requêtes réussies | 100 % |
| Temps de réponse moyen | 32,76 ms |
| Temps de réponse p95 | 131,68 ms |
| Temps de réponse maximum | 180,74 ms |
| Débit moyen | 16,37 requêtes/s |

Les deux seuils sont respectés.

**Lien avec l'objectif du sujet.** Le plan de déploiement vise 500 ambulances avec une position toutes les 5 secondes, soit **100 requêtes par seconde**. Ce test envoie environ 17 requêtes par seconde, c'est-à-dire environ **un sixième de la cible**. Il montre que l'API fonctionne correctement sous cette charge, mais il **ne valide pas** les 500 ambulances.

**Lancer le test :** l'application doit déjà tourner (étape 3) et k6 doit être installé.

```bash
k6 run tests/load-test.js
```

### 9. Plan de déploiement

Le plan est dans `docs/deployment-plan.md`. Il propose trois environnements (développement, staging, production) et un déploiement sur Kubernetes avec Terraform. Il décrit aussi la mise à l'échelle, la supervision avec Prometheus et Grafana, et les sauvegardes de PostgreSQL. Ce sont des propositions : seul l'environnement de développement avec Docker Compose est réalisé.

### 10. Limites connues

- **Sécurité :** l'API n'a pas d'authentification, donc tout identifiant valide est accepté. HTTPS n'est pas configuré.
- **Une seule instance d'API :** si plusieurs instances démarrent en même temps sur une base vide, la création des tables au démarrage peut provoquer des erreurs. En production, il faudrait une migration séparée (Alembic).
- **Base de données :** un seul PostgreSQL, sans réplication ni sauvegarde automatique. Le volume Docker n'est pas une sauvegarde.
- **Supervision :** seuls les healthchecks existent. Il n'y a pas d'endpoint `/metrics`, ni Prometheus, ni Grafana.
- **Volume de données :** la table grandit sans limite. À 100 mises à jour par seconde, cela représente environ 8,6 millions de lignes par jour.
- **Charge :** la cible de 500 ambulances n'est pas validée (voir la section 8).
- **Dépendances :** les versions de `requirements.txt` ne sont pas figées, donc le build peut changer avec le temps.

### 11. Conclusion

Ce projet livre une API FastAPI connectée à PostgreSQL, lancée avec Docker Compose, un test de charge k6 à 50 ambulances et un plan de déploiement pour la production. Il fonctionne en local et ses limites sont documentées. Le plan de déploiement indique les étapes à suivre pour aller vers 500 ambulances et 99,5 % de disponibilité.

---

**Projet réalisé dans le cadre du test technique PFE – ING-06, AmbuLink.**
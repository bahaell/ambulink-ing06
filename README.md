# AmbuLink – ING-06
## API de suivi de position des ambulances

### 1. Présentation du projet

Dans le cadre du test technique pour le sujet ING-06, j'ai réalisé un petit prototype d'une API permettant d'enregistrer et de consulter la position GPS des ambulances.

L'objectif est de proposer une première base simple qui montre comment une API peut communiquer avec une base de données, tout en utilisant Docker pour faciliter le lancement de l'application.

### 2. Technologies utilisées

- **Python / FastAPI :** développement de l'API REST.
- **PostgreSQL :** stockage des positions GPS.
- **Docker :** création de l'image de l'API et exécution des services dans des conteneurs.
- **Docker Compose :** lancement et gestion de l'API et de la base de données.

### 3. Architecture

Le projet contient deux services principaux :

- **API :** reçoit les demandes, valide les coordonnées GPS et communique avec la base de données.
- **Database :** stocke les positions des ambulances dans PostgreSQL.

Les deux services communiquent à travers un réseau Docker interne. L'API est accessible depuis la machine locale sur le port `8000`, tandis que la base de données n'expose pas directement son port à l'extérieur.

Un volume Docker nommé est utilisé pour conserver les données PostgreSQL.

### 4. Structure du projet

```text
ambulink-ing06/
│
├── api/
│   ├── app/
│   │   └── main.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── docs/
│   └── deployment-plan.md
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

### 5. Lancement du projet

**Prérequis :**
- Docker Desktop installé et démarré.
- Docker Compose disponible.

**Étape 1 :** Créer le fichier `.env` à partir du fichier d'exemple.

```powershell
Copy-Item .env.example .env
```

**Étape 2 :** Construire et démarrer les services.

```bash
docker compose up --build -d
```

**Étape 3 :** Vérifier l'état des conteneurs.

```bash
docker compose ps
```

Le service PostgreSQL doit afficher l'état `healthy`.

**Étape 4 :** Accéder à la documentation interactive de l'API.

http://localhost:8000/docs

Pour arrêter les services :

```bash
docker compose down
```

Les données PostgreSQL sont conservées dans un volume Docker nommé. Pour les supprimer également, il faut utiliser `docker compose down -v`.

### 6. Endpoints disponibles

| Méthode | Endpoint | Description |
|---|---|---|
| GET | `/health` | Vérifier l'état de l'API et la connexion à la base de données |
| POST | `/ambulances/{ambulance_id}/location` | Enregistrer une position GPS |
| GET | `/ambulances/{ambulance_id}/location` | Récupérer la dernière position enregistrée |

**Exemple de requête POST :**

```json
{
  "latitude": 36.8065,
  "longitude": 10.1815
}
```

**Exemple d'identifiant :** `AMB-001`

### 7. Tester l'API

La documentation interactive de FastAPI est disponible à l'adresse suivante :

http://localhost:8000/docs

Elle permet de tester les différents endpoints directement depuis le navigateur.

### 8. Quelques choix techniques

J'ai utilisé un healthcheck PostgreSQL pour vérifier que la base de données est réellement prête avant de démarrer l'API.

J'ai également ajouté un volume Docker pour éviter de perdre les données lorsque les conteneurs sont arrêtés ou recréés.

Enfin, les paramètres de connexion à la base de données sont transmis à travers des variables d'environnement afin de ne pas les écrire directement dans le code.

### 9. Limites du prototype

Cette réalisation représente une première version pour tester le fonctionnement de l'API et de la base de données.

Elle ne couvre pas encore l'authentification des ambulances, la gestion de plusieurs instances de l'API ou la haute disponibilité. Ces aspects seront pris en compte dans le plan de déploiement proposé pour un environnement de production.

---

**Projet réalisé dans le cadre du test technique PFE – ING-06, AmbuLink.**
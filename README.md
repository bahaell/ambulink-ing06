# AmbuLink – ING-06
## API de suivi de position des ambulances

### 1. Présentation du projet

Dans le cadre du test technique pour le sujet ING-06, j'ai réalisé un petit prototype d'une API permettant d'enregistrer et de consulter les positions GPS des ambulances.

L'objectif est de mettre en place une première version fonctionnelle pour montrer comment une API peut communiquer avec une base de données, tout en utilisant Docker pour faciliter le lancement et l'exécution de l'application.

Le travail réalisé se concentre principalement sur le fonctionnement de l'API, la communication avec PostgreSQL et le déploiement local avec Docker Compose.

### 2. Technologies utilisées

- **Python / FastAPI :** développement de l'API REST.
- **PostgreSQL :** stockage des positions GPS des ambulances.
- **Docker :** création de l'image de l'API et exécution des services dans des conteneurs.
- **Docker Compose :** configuration et lancement de l'API et de la base de données.
- **k6 :** réalisation d'un test de charge pour observer le comportement de l'API sous plusieurs requêtes.

### 3. Architecture du prototype

Le prototype contient deux services principaux :

- **API :** reçoit les requêtes, valide les coordonnées GPS et communique avec la base de données.
- **Database :** utilise PostgreSQL pour stocker les positions des ambulances.

Les deux services communiquent à travers un réseau Docker interne. L'API est accessible depuis la machine locale sur le port `8000`, tandis que la base de données n'expose pas directement son port à l'extérieur.

Un volume Docker nommé est également utilisé pour conserver les données PostgreSQL, même lorsque les conteneurs sont arrêtés ou recréés.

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
├── tests/
│   └── load-test.js
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

### 5. Lancement du projet

#### Prérequis

- Git installé.
- Docker Desktop installé et démarré.
- Docker Compose disponible.

#### Étape 1 : Cloner le dépôt

```bash
git clone https://github.com/bahaell/ambulink-ing06.git
cd ambulink-ing06
```

#### Étape 2 : Préparer les variables d'environnement

Créer le fichier `.env` à partir du fichier d'exemple :

```powershell
Copy-Item .env.example .env
```

Le fichier `.env` contient les paramètres nécessaires à la connexion PostgreSQL. Il permet de séparer la configuration du code source.

#### Étape 3 : Construire et démarrer les services

```bash
docker compose up --build -d
```

Cette commande construit l'image de l'API et démarre les deux services en arrière-plan.

#### Étape 4 : Vérifier l'état des conteneurs

```bash
docker compose ps
```

Les deux services disposent d'un healthcheck :

- PostgreSQL vérifie que la base de données est prête à accepter les connexions.
- L'API vérifie son endpoint `/health`, qui contrôle également la connexion à PostgreSQL.

Les services doivent afficher l'état `healthy` lorsque leurs vérifications réussissent.

#### Étape 5 : Accéder à l'API

La documentation interactive de FastAPI est disponible à l'adresse suivante :

http://localhost:8000/docs

Elle permet de consulter les endpoints et de les tester directement depuis le navigateur.

#### Arrêter les services

Pour arrêter les conteneurs :

```bash
docker compose down
```

Les données PostgreSQL restent conservées dans le volume Docker nommé.

Pour supprimer également le volume et les données qu'il contient :

```bash
docker compose down -v
```

**Attention :** cette dernière commande supprime définitivement les données stockées dans le volume.

### 6. Endpoints disponibles

| Méthode | Endpoint | Description |
|---|---|---|
| GET | `/health` | Vérifier l'état de l'API et la connexion à la base de données |
| POST | `/ambulances/{ambulance_id}/location` | Enregistrer une nouvelle position GPS |
| GET | `/ambulances/{ambulance_id}/location` | Récupérer la dernière position enregistrée |

#### Exemple de requête POST

Pour enregistrer la position d'une ambulance, l'API reçoit les coordonnées suivantes :

```json
{
  "latitude": 36.8065,
  "longitude": 10.1815
}
```

Exemple d'identifiant : `AMB-001`.

L'API vérifie que les coordonnées sont dans les plages valides avant de les enregistrer dans PostgreSQL.

Lorsqu'une position est enregistrée, une date et une heure sont également sauvegardées.

Pour récupérer la dernière position d'une ambulance, il suffit d'utiliser son identifiant dans l'endpoint GET correspondant.

### 7. Test de charge avec k6

J'ai également réalisé un test de charge avec k6 afin d'observer le comportement de l'API lorsque plusieurs utilisateurs envoient des positions GPS.

#### Configuration du test

- 50 utilisateurs virtuels (VUs).
- Durée du test : 30 secondes.
- Une requête d'envoi de position GPS toutes les 3 secondes environ par utilisateur.
- Seuil de taux d'erreur inférieur à 1 %.
- Temps de réponse p95 inférieur à 1 seconde.

#### Résultats obtenus

| Indicateur | Résultat |
|---|---:|
| Utilisateurs virtuels | 50 |
| Requêtes exécutées | 500 |
| Requêtes réussies | 100 % |
| Requêtes échouées | 0 % |
| Temps de réponse moyen | 32,76 ms |
| Temps de réponse p95 | 131,68 ms |
| Temps de réponse maximum | 180,74 ms |
| Débit moyen | 16,37 requêtes/s |

Les résultats obtenus respectent les seuils définis dans le scénario de test. Aucune requête n'a échoué pendant cette exécution.

Ce test donne une première indication sur le comportement de l'API sous la charge simulée. Il ne permet cependant pas de confirmer que la plateforme peut supporter 500 ambulances en conditions réelles.

#### Exécuter le test

Pour reproduire le test, k6 doit être installé sur la machine.

Depuis le dossier du projet, lancer :

```bash
k6 run tests/load-test.js
```

### 8. Quelques choix techniques

J'ai utilisé un healthcheck PostgreSQL pour vérifier que la base de données est réellement prête avant le démarrage de l'API.

Un deuxième healthcheck a été ajouté à l'API pour vérifier son fonctionnement et sa connexion à la base de données.

J'ai également utilisé un volume Docker nommé afin de conserver les données PostgreSQL après l'arrêt ou la recréation des conteneurs.

Pour la communication entre les services, l'API utilise le nom du service PostgreSQL comme adresse de connexion au sein du réseau Docker interne.

Enfin, les paramètres de connexion à la base de données sont transmis à travers des variables d'environnement afin d'éviter de les écrire directement dans le code source.

### 9. Limites du prototype

Cette réalisation représente une première version destinée à tester le fonctionnement de l'API et de la base de données.

Elle ne couvre pas encore certains aspects nécessaires pour un environnement de production, notamment :

- L'authentification et la sécurisation des communications avec les ambulances.
- La gestion de plusieurs instances de l'API.
- La haute disponibilité de la base de données.
- La supervision complète de l'infrastructure.
- La gestion d'un volume important de positions GPS.

Ces aspects sont abordés dans le plan de déploiement proposé dans le dossier `docs/`.

### 10. Conclusion

Ce prototype m'a permis de mettre en place une API fonctionnelle, de la connecter à PostgreSQL et de faciliter son lancement avec Docker Compose.

Le test de charge réalisé avec k6 a également permis d'observer son comportement dans un scénario de 50 utilisateurs virtuels.

Pour aller plus loin, une architecture basée sur Kubernetes, avec une API déployée sur plusieurs instances, une base de données hautement disponible et des outils de supervision, pourrait être envisagée pour répondre aux besoins d'une plateforme comme AmbuLink.

---

**Projet réalisé dans le cadre du test technique PFE – ING-06, AmbuLink.**
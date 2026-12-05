# Plan de déploiement – AmbuLink ING-06

**Contexte.** Le prototype (API FastAPI + PostgreSQL, lancé avec Docker Compose) fonctionne en local. Ce plan explique comment le déployer en production pour suivre plus de 500 ambulances avec une disponibilité de 99,5 %. Tout ce qui est décrit ici est une **proposition** : seul l'environnement de développement existe aujourd'hui.

## 1. Environnements

| Environnement | Outil | Rôle |
|---|---|---|
| Développement | Docker Compose | Lancer l'API et PostgreSQL en local et tester les changements. |
| Staging | Kubernetes (petit cluster) | Copie réduite de la production : tests d'intégration et tests de charge avec k6. |
| Production | Kubernetes (cloud) | Service réel avec plusieurs réplicas et supervision. |

- **Terraform** crée l'infrastructure (réseau, cluster, base) pour garder des environnements reproductibles.
- Un pipeline **CI/CD** construit l'image Docker, lance les tests, puis déploie en staging et ensuite en production.
- **Secrets :** fichier `.env` non versionné en développement ; Kubernetes Secrets (ou un gestionnaire de secrets du cloud) en staging et en production.

## 2. Mise à l'échelle

- **Charge visée :** 500 ambulances × 1 position toutes les 5 s = **100 mises à jour par seconde**, soit environ 8,6 millions de lignes par jour.
- **API :** elle est stateless, donc on lance plusieurs réplicas derrière un Load Balancer. Le **HPA** ajuste leur nombre selon le CPU : minimum 2 réplicas pour la disponibilité, maximum limité pour maîtriser les coûts.
- **Création des tables :** elle doit sortir de l'API et passer dans une migration (Alembic) exécutée une seule fois avant de démarrer plusieurs réplicas.
- **PostgreSQL :** c'est le point sensible. On ajoute **PgBouncer** pour limiter les connexions quand le nombre de réplicas augmente. L'index `idx_ambulance_location_latest` sur `(ambulance_id, recorded_at DESC, id DESC)` est déjà présent. Plus tard : partitionnement par date et suppression des anciennes positions.
- **Broker (RabbitMQ, Kafka ou NATS) :** 100 insertions par seconde est une charge modérée. On l'ajoute seulement si les tests montrent des pics, ou pour diffuser les positions en temps réel.
- **Validation :** les tests k6 en staging doivent confirmer la cible de 500 ambulances. Le test actuel (50 ambulances) n'en couvre qu'une partie.

## 3. Supervision

- **Prometheus** collecte les métriques de l'API (requêtes, erreurs 5xx, latence p95), du cluster et de PostgreSQL (`postgres_exporter`). Cela demande d'ajouter un endpoint `/metrics` à l'API.
- **Grafana** affiche les tableaux de bord. **Alertmanager** envoie les alertes (email ou Slack).
- **Objectif 99,5 % :** environ 3,6 h d'indisponibilité maximum par mois.
- **Alertes principales :** `/health` en échec, erreurs 5xx au-dessus de 1 %, p95 au-dessus de 1 s, connexions PostgreSQL presque saturées, disque presque plein.
- **Aujourd'hui :** seuls les healthchecks Docker existent.

## 4. Sauvegardes et restauration

- Sauvegarde complète quotidienne de PostgreSQL.
- Archivage continu des journaux WAL pour restaurer à un instant précis (**PITR**).
- Stockage externe chiffré, dans une autre zone que la base.
- Test de restauration chaque mois.
- Objectifs proposés : **RPO ≤ 5 min** et **RTO ≤ 1 h**, à confirmer avec AmbuLink.
- La réplication améliore la disponibilité, mais ne remplace pas les sauvegardes. Le volume Docker du développement n'est pas une sauvegarde.

## Sécurité à prévoir en production

HTTPS via un Ingress, authentification des ambulances (clé API ou JWT), accès à la base limité aux pods de l'API (NetworkPolicy), et analyse des vulnérabilités des images Docker.
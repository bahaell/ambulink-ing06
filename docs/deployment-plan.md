# Plan de déploiement – AmbuLink ING-06

## 1. Environnements

Je propose de séparer le déploiement en trois environnements :

- **Développement :** utilisation de Docker Compose pour lancer l'API et PostgreSQL localement et tester les modifications.
- **Staging :** environnement proche de la production pour vérifier les nouvelles versions, tester les intégrations et effectuer des tests de charge avant leur validation.
- **Production :** déploiement sur une infrastructure cloud basée sur Kubernetes, avec une configuration adaptée à la disponibilité et à la montée en charge.

## 2. Mise à l'échelle

Pour supporter plus de 500 ambulances, je propose une API stateless déployée sur plusieurs réplicas derrière un Load Balancer.

Kubernetes permettra d'adapter automatiquement le nombre de réplicas selon la charge CPU et mémoire grâce au Horizontal Pod Autoscaler (HPA).

Les positions GPS peuvent générer un volume important de requêtes. Par exemple, avec 500 ambulances envoyant une position toutes les 5 secondes, le système doit traiter environ 100 mises à jour par seconde.

Pour mieux gérer ce flux, un message broker pourra être ajouté afin de découpler la réception des positions GPS de leur traitement et de leur stockage.

PostgreSQL pourra être déployé avec une configuration haute disponibilité, avec réplication et sauvegardes régulières.

## 3. Supervision et disponibilité

Je propose d'utiliser :

- **Prometheus :** collecte des métriques de l'API, des conteneurs et de la base de données.
- **Grafana :** visualisation des métriques et suivi de l'état de la plateforme.
- **Alerting :** notifications en cas d'indisponibilité, d'augmentation des erreurs ou de dégradation des performances.

Les principaux indicateurs à surveiller sont :
- Disponibilité de l'API, avec un objectif de 99,5 %.
- Temps de réponse, notamment la latence p95.
- Nombre de requêtes et taux d'erreurs HTTP 5xx.
- Utilisation CPU et mémoire.
- Nombre de connexions et temps de réponse PostgreSQL.
- Retard de traitement des messages GPS.

## 4. Sauvegardes et restauration

Pour protéger les données, je propose :

- Des sauvegardes automatiques et régulières de PostgreSQL.
- La conservation des sauvegardes dans un stockage externe sécurisé.
- L'activation de l'archivage des journaux WAL pour permettre une restauration à un instant précis (Point-in-Time Recovery).
- Des tests de restauration réguliers pour vérifier que les sauvegardes sont exploitables.

La réplication de la base de données améliore la disponibilité, mais ne remplace pas les sauvegardes.

## Conclusion

Le prototype Docker Compose permet de valider le fonctionnement de l'API et de PostgreSQL dans un environnement local. Pour la production, une architecture basée sur Kubernetes, une API scalable, une base de données haute disponibilité et une supervision continue permettraient de répondre progressivement aux besoins d'AmbuLink.
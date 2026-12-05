# Plan de déploiement – AmbuLink ING-06

## 1. Présentation

Le prototype réalisé avec FastAPI, PostgreSQL et Docker Compose permet de tester le fonctionnement de l'API et son interaction avec la base de données dans un environnement local.

Pour répondre aux besoins d'une plateforme comme AmbuLink, qui doit suivre les positions GPS de plus de 500 ambulances, une architecture plus évolutive sera nécessaire pour l'environnement de production.

Ce document présente une proposition de déploiement et les principaux éléments à prévoir pour assurer la disponibilité, la supervision et la montée en charge de la plateforme.

## 2. Environnements de déploiement

Je propose de séparer le déploiement en trois environnements :

- **Développement :** utilisation de Docker Compose pour lancer l'API et PostgreSQL localement, développer les fonctionnalités et tester les modifications.
- **Staging :** environnement proche de la production pour vérifier les nouvelles versions, tester les intégrations et effectuer des tests de charge avant leur validation.
- **Production :** déploiement sur une infrastructure cloud basée sur Kubernetes, avec une configuration adaptée à la disponibilité et à la montée en charge.

Pour faciliter la gestion de l'infrastructure cloud, Terraform pourra être utilisé pour créer et gérer les ressources nécessaires, comme le réseau, les machines et les services associés à Kubernetes.

Cette approche permettrait de garder une infrastructure reproductible et de suivre ses modifications à travers des fichiers de configuration versionnés.

## 3. Mise à l'échelle

Pour supporter plus de 500 ambulances, je propose une API stateless déployée sur plusieurs réplicas derrière un Load Balancer.

Kubernetes permettra de gérer ces réplicas et d'adapter automatiquement leur nombre selon la charge CPU et mémoire grâce au Horizontal Pod Autoscaler (HPA).

Les positions GPS peuvent générer un volume important de requêtes. Par exemple, avec 500 ambulances envoyant une position toutes les 5 secondes, le système doit traiter environ **100 mises à jour par seconde**.

Pour mieux gérer ce flux, un message broker comme RabbitMQ ou Kafka pourra être ajouté si le volume devient important. Il permettra de découpler la réception des positions GPS de leur traitement et de leur stockage, et de mieux absorber les pics de trafic.

PostgreSQL pourra également évoluer vers une configuration haute disponibilité, avec réplication et sauvegardes régulières.

La montée en charge de l'API devra être accompagnée d'une surveillance de la base de données afin d'éviter qu'elle devienne un point de saturation.

## 4. Supervision et disponibilité

Pour suivre l'état de la plateforme et détecter rapidement les problèmes, je propose d'utiliser :

- **Prometheus :** collecte des métriques de l'API, des conteneurs et de la base de données.
- **Grafana :** création de tableaux de bord pour visualiser les métriques et suivre l'état de la plateforme.
- **Alerting :** envoi de notifications en cas d'indisponibilité, d'augmentation des erreurs ou de dégradation des performances.

Les principaux indicateurs à surveiller seront :

- Disponibilité de l'API, avec un objectif de 99,5 %.
- Temps de réponse, notamment la latence p95.
- Nombre de requêtes reçues et taux d'erreurs HTTP 5xx.
- Utilisation CPU et mémoire des conteneurs.
- Nombre de connexions et temps de réponse PostgreSQL.
- Retard de traitement des messages GPS si un message broker est utilisé.

Les métriques permettront de mieux comprendre le comportement de la plateforme et d'identifier les ressources qui nécessitent une adaptation.

## 5. Sauvegardes et restauration

Les positions GPS représentent des données importantes pour le fonctionnement de la plateforme. Il est donc nécessaire de prévoir une stratégie de sauvegarde et de restauration.

Je propose de mettre en place :

- Des sauvegardes automatiques et régulières de PostgreSQL.
- La conservation des sauvegardes dans un stockage externe sécurisé.
- L'activation de l'archivage des journaux WAL pour permettre une restauration à un instant précis (Point-in-Time Recovery).
- Des tests de restauration réguliers pour vérifier que les sauvegardes sont exploitables.

La réplication de la base de données permettra d'améliorer sa disponibilité, mais elle ne remplace pas les sauvegardes.

## 6. Sécurité

Quelques mesures devront également être prévues pour protéger l'API et les données :

- Mise en place d'une authentification pour identifier les ambulances autorisées à envoyer des positions.
- Utilisation de HTTPS pour sécuriser les échanges entre les clients et l'API.
- Gestion des secrets et des paramètres sensibles à travers un service adapté, plutôt que de les stocker directement dans le code source.
- Limitation des accès à la base de données et aux services internes.
- Mise à jour régulière des images Docker et analyse des vulnérabilités.

Ces mesures permettront de réduire les risques liés aux accès non autorisés et à l'exposition des données.

## 7. Conclusion

Le prototype réalisé avec Docker Compose permet de valider le fonctionnement de l'API et de PostgreSQL dans un environnement local.

Pour un environnement de production, je propose une architecture basée sur Kubernetes pour gérer les instances de l'API, Terraform pour faciliter le provisionnement de l'infrastructure, ainsi que Prometheus et Grafana pour assurer la supervision.

Une évolution de PostgreSQL vers une configuration haute disponibilité et l'ajout éventuel d'un message broker permettront également de mieux répondre aux besoins de montée en charge.

Cette architecture constitue une proposition d'évolution du prototype. Les composants présentés dans ce document ne sont pas encore implémentés dans la réalisation actuelle.
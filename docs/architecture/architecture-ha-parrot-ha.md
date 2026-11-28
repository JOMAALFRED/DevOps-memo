# Architecture Kubernetes HA - parrot-ha

## 1. Objectif

Préparer un environnement Kubernetes multi-serveurs permettant
d'étudier la haute disponibilité du plan de contrôle et la tolérance
à la perte d'un serveur Kubernetes.

Cet environnement complète le cluster existant `parrot-home`.
Il ne le remplace pas.

## 2. Architecture prévue

| Composant | Configuration |
|---|---|
| Outil | K3d 5.9.0 |
| API de configuration K3d | k3d.io/v1alpha5 |
| Distribution | K3s v1.35.5+k3s1 |
| Nom | parrot-ha |
| Serveurs | 3 |
| Agents | 0 au départ |
| Datastore | etcd intégré |
| Load Balancer | Load Balancer K3d |
| API locale | localhost:6551 |
| Réseau | Subnet K3d automatique |

## 3. Rôle des serveurs

- Server 0 : initialisation du cluster etcd.
- Server 1 : membre supplémentaire du quorum etcd.
- Server 2 : troisième membre du quorum etcd.

Avec trois membres etcd, le quorum est de deux.
La perte d'un membre ne fait donc pas perdre le quorum.

## 4. Accès Kubernetes

Le point d'accès API prévu est :

https://localhost:6551

La configuration doit ajouter le futur contexte dans kubeconfig
sans modifier le contexte courant.

## 5. Répartition des applications

Les applications de démonstration seront déployées avec plusieurs
réplicas et des règles de répartition entre les nœuds.

Les stratégies Blue-Green et Canary déjà réalisées sur
`parrot-home` seront réintégrées dans cet environnement après
validation du cluster HA.

## 6. Limites de l'environnement

Cette architecture K3d est exécutée sur un seul ordinateur.
Elle permet d'expérimenter la panne d'un conteneur représentant
un nœud Kubernetes, mais ne protège pas contre la panne de
l'ordinateur hôte.

Le Load Balancer K3d local constitue également un composant
supplémentaire dont la disponibilité devra être prise en compte.

Il ne s'agit pas d'une architecture de production répartie
sur plusieurs machines physiques.

## 7. Conditions préalables

La création du cluster est reportée jusqu'à ce que les ressources
de la machine soient suffisantes.

Aucune commande de création ou de démarrage du cluster ne doit
être exécutée avant cette validation.

## 8. Commande de création future

Après validation des ressources :

k3d cluster create --config infrastructure/k3d/parrot-ha/config.yaml

Cette commande est documentée à titre prévisionnel.
Elle n'a pas été exécutée.

## 9. Disponibilité applicative

Un environnement applicatif séparé est préparé dans :

`apps/demo-web/k8s/ha/`

Il comprend :

- Un Deployment de trois réplicas.
- Un Service ClusterIP.
- Des sondes HTTP `/health`.
- Des limites et demandes de ressources.
- Une règle Topology Spread basée sur `kubernetes.io/hostname`.
- Un PodDisruptionBudget avec `minAvailable: 2`.

L'objectif est de répartir les trois Pods entre les trois serveurs
lorsque ceux-ci sont disponibles. En cas de perte d'un serveur,
les deux autres réplicas doivent continuer à répondre aux requêtes.

La règle Topology Spread utilise `DoNotSchedule` et
`nodeTaintsPolicy: Honor`. Elle permet au scheduler de tenir compte
des domaines de nœuds éligibles. Après la détection et le traitement
de la panne, le remplacement d'un Pod pourra être planifié sur
les nœuds restants si les ressources le permettent.

Le PodDisruptionBudget protège contre certaines interruptions
volontaires en maintenant au moins deux Pods disponibles.
Il ne bloque pas les pannes involontaires.

## 10. Image applicative

L'image initiale est :

`docker.io/library/devops-memo-demo:blue-1.0.0`

Elle devra être importée dans le cluster `parrot-ha` avant le
déploiement, car l'image présente dans l'ancien cluster n'est pas
automatiquement disponible dans le nouveau cluster.

## 11. Séparation des démonstrations

Les manifestes HA sont indépendants des environnements Blue-Green
et Canary existants. Les stratégies Argo Rollouts seront réintégrées
après validation du fonctionnement multi-nœuds.

La préparation des manifestes ne signifie pas que le cluster HA
est déjà créé ou que la tolérance aux pannes a été testée.

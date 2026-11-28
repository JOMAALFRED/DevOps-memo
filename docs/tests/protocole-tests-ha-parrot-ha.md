# Protocole de validation de la haute disponibilité - parrot-ha

## 1. Objectif

Vérifier la disponibilité du plan de contrôle Kubernetes et la
continuité de fonctionnement de l'application après la perte
d'un serveur du cluster.

Aucun test de panne ne doit être exécuté avant la validation
des ressources matérielles.

## 2. Conditions préalables

- Cluster K3d parrot-ha créé avec trois serveurs.
- Trois membres etcd opérationnels.
- Deux serveurs au minimum disponibles.
- Trois Pods applicatifs disponibles.
- Trois Pods répartis sur trois nœuds distincts.
- Service applicatif fonctionnel.
- Image devops-memo-demo:blue-1.0.0 disponible.
- Port API 6551 disponible lors de la création.
- Cluster parrot-home toujours opérationnel.

## 3. Test 1 - Disponibilité initiale

Vérifications :

- Les trois nœuds Kubernetes sont Ready.
- Les trois membres etcd sont opérationnels.
- Les trois réplicas applicatifs sont Ready.
- Chaque Pod est situé sur un nœud distinct.
- Le Service possède trois endpoints disponibles.
- La route HTTP /health retourne un statut HTTP 200.

Critère de réussite :

3 nœuds Ready et 3 Pods disponibles sur 3 nœuds distincts.

## 4. Test 2 - Perte d'un serveur Kubernetes

Simulation prévue :

Arrêter uniquement le conteneur représentant le serveur choisi,
par exemple k3d-parrot-ha-server-2.

Cette action sera exécutée uniquement après identification
formelle du conteneur appartenant au cluster parrot-ha.

Observations :

- Le serveur arrêté devient indisponible.
- Les deux autres serveurs maintiennent le quorum etcd.
- L'API Kubernetes reste accessible par le Load Balancer.
- Les deux Pods situés sur les serveurs survivants continuent
  de répondre aux requêtes.
- Le Pod affecté par la panne est éventuellement recréé sur
  un serveur survivant, selon les délais de détection et
  d'éviction Kubernetes.
- Le Service continue de fournir des endpoints disponibles.

Critère de réussite :

Deux serveurs restent opérationnels, le quorum est conservé
et l'application reste accessible avec au moins deux réplicas
disponibles.

Le temps de détection et de rétablissement sera mesuré.

## 5. Test 3 - Rétablissement du serveur

Simulation prévue :

Redémarrer le conteneur du serveur précédemment arrêté.

Observations :

- Le conteneur redémarre.
- Le serveur rejoint le cluster.
- Son état redevient Ready.
- Les trois membres etcd retrouvent leur état opérationnel.
- Le Deployment possède de nouveau trois réplicas disponibles.
- Le Service dispose de ses endpoints disponibles.

Critère de réussite :

Trois serveurs et trois réplicas applicatifs disponibles.

## 6. Test 4 - Interruption volontaire et PDB

Une opération contrôlée de maintenance sera simulée avec
kubectl drain sur un seul serveur.

Vérifications :

- Le PDB autorise une interruption si deux Pods restent disponibles.
- Une nouvelle interruption volontaire ne doit pas faire passer
  le nombre de Pods disponibles sous minAvailable: 2.
- Le serveur pourra être réintégré après la maintenance.

Ce test sera exécuté séparément du test de panne brutale.

## 7. Indicateurs à mesurer

| Indicateur | Mesure attendue |
|---|---|
| Nombre de serveurs disponibles | 3 puis 2 puis 3 |
| État du quorum etcd | Maintenu pendant la perte d'un serveur |
| Pods disponibles | 3 puis au moins 2 puis 3 |
| HTTP /health | HTTP 200 |
| Durée de détection de panne | À mesurer |
| Durée de rétablissement | À mesurer |
| Perte de requêtes HTTP | À mesurer |

## 8. Limites expérimentales

Les trois serveurs K3d sont hébergés sur le même ordinateur.
Ce laboratoire simule la perte d'un nœud Kubernetes, mais ne
protège pas contre la panne de l'hôte physique.

Le Load Balancer K3d constitue également un composant distinct
dont la panne n'est pas couverte par le test de perte d'un serveur.

Ces résultats ne doivent pas être présentés comme une tolérance
à la panne de l'ordinateur physique entier.

## 9. Statut des tests

Tous les tests sont à réaliser après augmentation de la RAM
et création effective du cluster parrot-ha.

Aucun résultat de test n'est considéré comme validé à ce stade.

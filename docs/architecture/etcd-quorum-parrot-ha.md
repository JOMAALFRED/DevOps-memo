# Haute disponibilité du datastore etcd - parrot-ha

## 1. Objectif

Étudier le fonctionnement du quorum etcd dans une architecture
K3s haute disponibilité composée de trois serveurs.

## 2. Architecture prévue

Chaque serveur K3s héberge :

- Le plan de contrôle Kubernetes.
- Le datastore etcd intégré.
- Les composants nécessaires au fonctionnement du nœud.

Les trois membres etcd forment un cluster distribué utilisant
le mécanisme de consensus Raft.

## 3. Calcul du quorum

La formule du quorum est :

Q = floor(N / 2) + 1

Avec N = 3 :

Q = floor(3 / 2) + 1
Q = 2

Deux membres doivent donc rester disponibles pour conserver
le quorum.

## 4. Scénarios de disponibilité

| Membres disponibles | Membres indisponibles | Quorum | Résultat |
|---|---:|---|---|
| 3/3 | 0 | Conservé | Fonctionnement normal |
| 2/3 | 1 | Conservé | Une panne tolérée |
| 1/3 | 2 | Perdu | Cluster etcd indisponible |

La perte du quorum empêche etcd d'accepter de nouvelles
modifications cohérentes du datastore.

## 5. Rôle du Load Balancer

Le Load Balancer K3d fournit un point d'accès commun à l'API
Kubernetes.

Lorsque l'un des serveurs est indisponible, les autres serveurs
doivent rester accessibles par le Load Balancer.

Dans ce laboratoire, le Load Balancer K3d reste toutefois un
composant unique sur la machine hôte.

## 6. Vérifications prévues après création

### 6.1 Vérifier les trois nœuds

kubectl --context k3d-parrot-ha get nodes -o wide

Résultat attendu : trois nœuds Ready.

### 6.2 Vérifier la disponibilité de l'API

kubectl --context k3d-parrot-ha get --raw='/readyz?verbose'

Résultat attendu : les contrôles de disponibilité de l'API
réussissent, notamment celui lié à etcd.

### 6.3 Vérifier les membres etcd

Une vérification dédiée de la liste des membres et de leur
état sera effectuée avec etcdctl et les certificats du cluster.

Les commandes exactes seront validées avec la version K3s
effectivement déployée.

## 7. Scénarios de panne prévus

### Scénario A : arrêt du serveur 3

- Deux membres etcd restent disponibles.
- Le quorum est conservé.
- L'API Kubernetes doit rester accessible.
- Le retour du troisième serveur doit rétablir les trois membres.

### Scénario B : arrêt de deux serveurs

- Un seul membre etcd reste disponible.
- Le quorum est perdu.
- Les modifications du datastore ne peuvent plus être
  garanties par le cluster.

Ce scénario est uniquement destiné à l'étude théorique.
Il ne sera pas exécuté pendant la première démonstration.

## 8. Limites du laboratoire

Les trois serveurs K3d fonctionneront sur le même ordinateur.
La perte de l'hôte physique affectera donc les trois membres.

Le Load Balancer K3d n'est pas lui-même redondé dans
cette architecture.

## 9. État des travaux

- Architecture à trois serveurs : préparée.
- Calcul du quorum : documenté.
- Cluster etcd : non créé.
- Vérification réelle des membres : en attente.
- Test de perte d'un serveur : en attente.

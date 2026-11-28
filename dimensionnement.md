# Dimensionnement des ressources Kubernetes

## 1. Objectif

Ce document présente les caractéristiques matérielles des environnements de travail, les ressources consommées par les clusters Kubernetes et les politiques de dimensionnement retenues pour le projet :

**Mise en œuvre d’une architecture Kubernetes hautement disponible avec stratégies de déploiement Blue-Green et Canary.**

L'objectif est de maîtriser la consommation CPU et mémoire pendant les expérimentations, les déploiements progressifs et les tests de disponibilité.

## 2. Environnements de travail

Le projet utilise deux environnements indépendants partageant le même dépôt Git.

### 2.1 Environnement Parrot-home

Environnement personnel de développement et d'expérimentation.

| Paramètre | Configuration observée |
|---|---|
| Système | Parrot Security 7.4 |
| Ordinateur | ASUS VivoBook X510QA |
| Processeur | AMD A12-9720P |
| Nombre de cœurs | 4 |
| RAM physique | 6,7 GiB |
| RAM disponible | 1,9 GiB |
| Swap | 0 |
| Disque système | 119 Go |
| Espace disque disponible | 98 Go |
| Conteneurisation | Docker |
| Orchestration | K3s dans k3d |

### 2.2 Environnement SmartOne

Environnement professionnel de réalisation et de validation.

| Paramètre | Configuration de référence |
|---|---|
| Système | Windows 11 Pro |
| Ordinateur | HP EliteDesk 800 G2 DM |
| Processeur | Intel Core i5-6500 |
| Cœurs / processeurs logiques | 4 / 4 |
| RAM physique | 7,88 Go |
| Limite mémoire WSL2 | 4 Go |
| Processeurs WSL2 | 4 |
| Swap WSL2 | 2 Go |
| Conteneurisation | Docker Desktop |
| Orchestration | K3s dans k3d |

Ces valeurs décrivent la configuration de référence enregistrée pour SmartOne. Elles devront être actualisées lors du prochain relevé dans cet environnement.

Les limites WSL2 et Docker Desktop ne représentent pas des réservations indépendantes de mémoire physique et ne doivent pas être additionnées à la RAM de l'ordinateur.

## 3. Mesures observées sur Parrot-home

Relevé effectué le 28 novembre 2026 à 11h59.

### 3.1 Utilisation du système

| Indicateur | Valeur |
|---|---:|
| CPU disponibles | 4 |
| Mémoire totale | 6,7 GiB |
| Mémoire utilisée | 4,9 GiB |
| Mémoire libre | 392 MiB |
| Mémoire disponible | 1,9 GiB |
| Swap utilisé | 0 |
| Espace disque disponible | 98 Go |

### 3.2 Utilisation du nœud Kubernetes

| Indicateur | Valeur |
|---|---:|
| Nœud | k3d-parrot-home-server-0 |
| État | Ready |
| CPU utilisé | 248m |
| CPU utilisé (%) | 6 % |
| Mémoire utilisée | 1 557 MiB |
| Mémoire utilisée (%) | 74 % |
| Serveurs | 1 |
| Agents | 0 |
| Version K3s | v1.35.5+k3s1 |

Ces mesures représentent un instantané du fonctionnement du laboratoire. Elles ne constituent pas des performances garanties.

## 4. Politique de dimensionnement

### 4.1 Ressources des applications

Les applications doivent déclarer des requests et des limits afin de permettre à Kubernetes de gérer leur placement et de contrôler leur consommation.

Une configuration de référence légère est :

```yaml
resources:
  requests:
    cpu: 100m
    memory: 128Mi
  limits:
    cpu: 500m
    memory: 256Mi
```

Les valeurs doivent être adaptées aux besoins réels de chaque conteneur.

### 4.2 Ressources de l'application HA préparée

Le manifeste `apps/demo-web/k8s/ha/deployment.yaml` définit une configuration plus légère :

| Paramètre | Request | Limit |
|---|---:|---:|
| CPU | 25m | 200m |
| Mémoire | 32Mi | 96Mi |

Cette configuration appartient à l'architecture HA préparée et validée statiquement. Elle n'a pas encore été expérimentée dans un cluster à trois serveurs.

### 4.3 ResourceQuota et LimitRange

Le dépôt contient des politiques déclaratives pour le namespace `memo-saas`.

| Ressource | Valeur définie |
|---|---:|
| CPU requests | 500m |
| CPU limits | 1200m |
| Mémoire requests | 512Mi |
| Mémoire limits | 1152Mi |
| Nombre maximal de Pods | 10 |

Le LimitRange définit également :

| Paramètre | CPU | Mémoire |
|---|---:|---:|
| Request par défaut | 100m | 128Mi |
| Limit par défaut | 500m | 256Mi |
| Minimum | 50m | 64Mi |
| Maximum | 500m | 512Mi |

**État d'application :** aucun ResourceQuota ni LimitRange n'a été détecté dans le cluster Parrot-home lors du relevé du 28 novembre 2026. Ces valeurs décrivent donc les manifestes du dépôt et ne doivent pas être présentées comme des contraintes actives de ce cluster.

L'état de SmartOne devra être vérifié séparément.

## 5. Contraintes de dimensionnement

L'environnement Parrot-home possède quatre cœurs CPU et 6,7 GiB de RAM physique. Le cluster utilise déjà une partie importante de ses ressources mémoire.

Le déploiement de plusieurs serveurs K3s sur cette même machine pourrait entraîner une pression mémoire supplémentaire.

La création du cluster HA à trois serveurs reste donc conditionnée par :

- Une capacité mémoire disponible suffisante.
- Une vérification de la consommation Docker.
- Une capacité CPU compatible avec trois serveurs K3s.
- La validation du stockage disponible.
- La stabilité préalable de Parrot-home.

### 5.1 Limites de la haute disponibilité locale

Même avec trois serveurs K3s, un laboratoire hébergé sur un seul ordinateur ne protège pas contre la panne physique de cet ordinateur.

La disponibilité des composants Kubernetes et la tolérance à la panne de l'infrastructure physique constituent deux niveaux distincts.

## 6. Méthode de suivi

Avant toute évolution du laboratoire, les indicateurs suivants doivent être relevés :

- Utilisation CPU et mémoire de l'hôte.
- Utilisation CPU et mémoire des nœuds Kubernetes.
- État Ready des nœuds.
- Présence éventuelle des conditions MemoryPressure et DiskPressure.
- Nombre de redémarrages des Pods.
- Espace disque disponible.
- Consommation des composants Argo CD, Argo Rollouts et monitoring.

Les mesures devront être datées et associées à l'environnement concerné afin d'éviter toute confusion entre SmartOne et Parrot-home.

## 7. Conclusion

Le dimensionnement doit rester adapté aux capacités réelles du matériel disponible.

Les expérimentations Blue-Green et Canary peuvent être poursuivies sur les clusters à un serveur. En revanche, le déploiement de l'architecture HA à trois serveurs nécessite une validation matérielle préalable et des mesures complémentaires.

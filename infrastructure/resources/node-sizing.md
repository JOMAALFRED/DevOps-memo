
# Politiques de dimensionnement des ressources Kubernetes

## 1. Objectif

Ce document décrit les politiques de dimensionnement CPU et mémoire définies pour les ressources Kubernetes du projet DevOps-memo.

Il complète le document principal `dimensionnement.md`, qui présente les caractéristiques matérielles des environnements SmartOne et Parrot-home ainsi que les mesures observées.

Les configurations présentées ici sont déclaratives. Leur application effective doit être vérifiée séparément dans chaque cluster.

## 2. Gestion des ressources des conteneurs

Chaque application doit, dans la mesure du possible, déclarer des demandes de ressources (`requests`) et des limites (`limits`).

- `requests` : ressources utilisées par Kubernetes pour planifier les Pods.
- `limits` : plafonds de consommation imposés aux conteneurs.

Exemple de configuration de référence pour une application légère :

```yaml
resources:
requests:
cpu: 100m
memory: 128Mi
limits:
cpu: 500m
memory: 256Mi
```

Ces valeurs constituent un exemple de dimensionnement. Elles ne remplacent pas les valeurs spécifiques déclarées dans les manifestes de chaque application.

## 3. ResourceQuota

Le fichier `resource-quota.yaml` définit un quota pour le namespace `memo-saas`.

| Ressource | Valeur maximale |
|---|---:|
| CPU requests | 500m |
| CPU limits | 1200m |
| Mémoire requests | 512Mi |
| Mémoire limits | 1152Mi |
| Nombre de Pods | 10 |

Le ResourceQuota contrôle la consommation cumulée des ressources dans son namespace.

Il ne s'applique pas automatiquement aux autres namespaces du projet, notamment `devops-memo-bluegreen`, `devops-memo-canary` et `devops-memo-ha`.

## 4. LimitRange

Le fichier `limit-range.yaml` définit des valeurs par défaut et des bornes de ressources pour les conteneurs du namespace `memo-saas`.

| Paramètre | CPU | Mémoire |
|---|---:|---:|
| Request par défaut | 100m | 128Mi |
| Limit par défaut | 500m | 256Mi |
| Minimum | 50m | 64Mi |
| Maximum | 500m | 512Mi |

Le LimitRange contribue à éviter les déclarations de ressources incohérentes ou excessives à l'intérieur du namespace concerné.

## 5. Dimensionnement de l'application de démonstration

L'application `demo-web` utilise des ressources adaptées à son fonctionnement léger.

Pour l'architecture HA préparée, le Deployment déclare :

| Ressource | Request | Limit |
|---|---:|---:|
| CPU | 25m | 200m |
| Mémoire | 32Mi | 96Mi |

Cette configuration figure dans `apps/demo-web/k8s/ha/deployment.yaml`.

Elle a été validée lors du rendu Kustomize, mais n'a pas encore été testée dans un cluster HA à trois serveurs.

Les configurations Blue-Green et Canary possèdent leurs propres paramètres dans leurs manifestes respectifs.

## 6. Vérification des politiques

Les commandes suivantes permettent de contrôler les quotas et les limites déclarés dans un cluster.

```bash
CTX="argocd-parrot-home"

kubectl --context "$CTX" get resourcequotas -A

kubectl --context "$CTX" get limitranges -A

kubectl --context "$CTX" describe resourcequota -n memo-saas

kubectl --context "$CTX" describe limitrange -n memo-saas
```

Ces commandes sont des opérations de consultation. Elles ne créent et ne modifient aucune politique.

L'absence de résultat indique qu'aucun objet correspondant n'est actuellement présent dans le cluster interrogé.

## 7. État d'application et précautions

Les fichiers `resource-quota.yaml` et `limit-range.yaml` sont présents dans le dépôt.

Lors du contrôle de Parrot-home effectué le 28 novembre 2026, aucune ressource ResourceQuota ou LimitRange active n'a été retournée.

L'état de SmartOne doit être vérifié séparément avant de considérer ces politiques comme effectivement appliquées dans cet environnement.

Toute évolution des quotas doit tenir compte :
- des capacités matérielles du cluster ;
- des requests et limits des applications ;
- de la consommation réelle des Pods ;
- des besoins des composants système ;
- du nombre de réplicas nécessaires aux stratégies Blue-Green et Canary.

Aucun changement de quota ne doit être appliqué sans vérification préalable de ses conséquences.

## 8. Conclusion

Le dimensionnement des ressources constitue un élément important de la stabilité et de la disponibilité d'un cluster Kubernetes.

Les demandes et limites des conteneurs, les quotas et les LimitRanges doivent être adaptés aux capacités réelles de chaque environnement.

Les politiques déclarées dans le dépôt doivent toujours être distinguées de celles effectivement appliquées dans les clusters.

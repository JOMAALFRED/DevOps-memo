
# Infrastructure Kubernetes et supervision

## 1. Objectif

Ce répertoire regroupe les ressources d'infrastructure communes au projet DevOps-memo.

Il contient les politiques de gestion des ressources Kubernetes ainsi que les configurations des composants de supervision.

Les configurations sont versionnées dans Git et gérées à travers Kustomize et Argo CD.

## 2. Organisation

| Fichier ou répertoire | Description |
|---|---|
| namespace.yaml | Déclaration du namespace d'infrastructure historique |
| resource-quota.yaml | Politique de quotas CPU, mémoire et Pods |
| limit-range.yaml | Valeurs par défaut et limites des conteneurs |
| tests/ | Manifestes destinés aux tests manuels |
| monitoring/ | Configuration Prometheus, Grafana et métriques Kubernetes |
| node-sizing.md | Documentation technique du dimensionnement |

## 3. Gestion des ressources

Les politiques ResourceQuota et LimitRange sont définies pour le namespace `memo-saas`.

Le ResourceQuota fixe les limites cumulées suivantes :

- CPU requests : 500m.
- CPU limits : 1200m.
- Mémoire requests : 512Mi.
- Mémoire limits : 1152Mi.
- Nombre maximal de Pods : 10.

Le LimitRange définit les demandes et limites par défaut ainsi que les bornes applicables aux conteneurs.

Ces configurations sont déclaratives. Leur présence dans Git ne garantit pas qu'elles sont appliquées dans tous les clusters.

Les politiques doivent être vérifiées séparément sur SmartOne et Parrot-home.

## 4. Supervision

Le répertoire `monitoring/` contient les configurations des composants suivants :

- Prometheus : collecte et stockage des métriques.
- Grafana : visualisation des indicateurs.
- kube-state-metrics : exposition de l'état des ressources Kubernetes.
- Argo Rollouts : métriques relatives aux stratégies de déploiement.
- Traefik : collecte des métriques lorsque le composant est présent dans l'environnement concerné.

Les tableaux de bord sont stockés dans `monitoring/dashboards/`.

Le tableau de bord Argo Rollouts suit les applications de démonstration Blue-Green et Canary.

La disponibilité des différentes cibles de métriques dépend des composants effectivement installés dans chaque cluster.

## 5. Gestion avec Kustomize

Le fichier `kustomization.yaml` de ce répertoire référence les ressources d'infrastructure et le sous-répertoire de supervision.

Le rendu peut être contrôlé sans appliquer les manifestes :

```bash
kubectl kustomize infrastructure/resources
```

Cette commande vérifie la construction des ressources par Kustomize, sans modifier un cluster.

## 6. Vérification dans un cluster

Exemples de commandes de consultation :

```bash
CTX="argocd-parrot-home"

kubectl --context "$CTX" get namespaces

kubectl --context "$CTX" get resourcequotas -A

kubectl --context "$CTX" get limitranges -A

kubectl --context "$CTX" get pods -n monitoring

kubectl --context "$CTX" get services -n monitoring
```

Pour SmartOne, utiliser le contexte Kubernetes correspondant à cet environnement.

## 7. Précautions

- Ne pas appliquer automatiquement les politiques sans vérifier leur impact.
- Ne pas confondre les ressources déclarées et les ressources actives.
- Vérifier la disponibilité des composants de supervision avant de configurer leurs cibles Prometheus.
- Adapter les requests et limits aux capacités matérielles de chaque environnement.
- Préserver la séparation entre SmartOne et Parrot-home.

## 8. Documentation associée

- `dimensionnement.md` : caractéristiques matérielles et mesures des environnements.
- `infrastructure/resources/node-sizing.md` : politiques techniques de dimensionnement.
- `docs/architecture/` : documents de conception.
- `docs/tests/` : protocoles de validation.

# DevOps-memo

## Sujet du mémoire

**Mise en œuvre d’une architecture Kubernetes hautement disponible avec stratégies de déploiement Blue-Green et Canary**

## 1. Présentation du projet

Ce dépôt regroupe les sources, les manifestes Kubernetes, les configurations GitOps, les procédures de validation et la documentation technique du mémoire de Licence 3.

Le projet utilise une application web légère, stateless et sans base de données. Cette application permet de visualiser les versions déployées et d'expérimenter les stratégies de déploiement progressif avec Kubernetes et Argo Rollouts.

## 2. Objectifs

- Concevoir une architecture Kubernetes hautement disponible.
- Conteneuriser une application web de démonstration.
- Mettre en œuvre les stratégies Blue-Green et Canary.
- Automatiser la gestion des applications avec Argo CD et GitOps.
- Superviser les ressources et les déploiements.
- Préparer et définir des tests de disponibilité, de panne et de récupération.

## 3. Environnements de travail

Le projet utilise deux environnements indépendants partageant le même dépôt GitHub.

### 3.1 Parrot-home

Environnement personnel de développement et d'expérimentation.

- Système : Parrot OS.
- Kubernetes : K3s dans k3d.
- Cluster : `parrot-home`.
- Nœuds : un serveur, aucun agent.
- GitOps : Argo CD.
- Déploiements progressifs : Argo Rollouts.

Les tests HTTP réalisés le 28 novembre 2026 ont confirmé :

| Service | Version | Réponse |
|---|---|---|
| Blue-Green Stable | GREEN 2.0.0 | HTTP 200 |
| Blue-Green Preview | GREEN 2.0.0 | HTTP 200 |
| Canary Stable | BLUE 1.0.0 | HTTP 200 |
| Canary Candidate | BLUE 1.0.0 | HTTP 200 |

Ces résultats valident l'accessibilité des services dans leur état actuel. Ils ne démontrent pas encore une progression Canary entre deux versions.

Traefik est absent de l'état actuellement vérifié de Parrot-home. Les tests HTTP ont été réalisés avec `kubectl port-forward`.

### 3.2 SmartOne

Environnement de réalisation et de validation en entreprise.

- Système : Windows 11 Pro, Docker Desktop et WSL2.
- Kubernetes : K3s dans k3d.
- Cluster : `Devops-memo`.
- Nœuds : un serveur, aucun agent.
- GitOps : Argo CD.
- Déploiements progressifs : Argo Rollouts.

Les configurations propres à SmartOne sont regroupées dans :

`apps/demo-web/k8s/overlays/smartone/`

Les environnements SmartOne et Parrot-home partagent le dépôt, mais leurs configurations d'exécution restent distinctes.

## 4. Architecture HA préparée

Une architecture cible nommée `parrot-ha` a été conçue avec les caractéristiques suivantes :

- Trois serveurs K3s.
- Aucun agent dédié dans cette première configuration.
- Datastore etcd intégré.
- Quorum de deux membres sur trois.
- Trois réplicas applicatifs.
- PodDisruptionBudget avec `minAvailable: 2`.

Les manifestes HA ont été assemblés et validés localement avec Kustomize.

**Important : le cluster `parrot-ha` n'a pas encore été créé.** Les tests de perte de serveur, de quorum et de récupération restent à réaliser.

Les trois serveurs étant prévus sur une seule machine physique, cette architecture cible ne garantit pas la tolérance à la panne de l'hôte physique.

## 5. Technologies utilisées

| Domaine | Technologies |
|---|---|
| Conteneurisation | Docker |
| Orchestration | Kubernetes, K3s |
| Gestion des clusters locaux | k3d |
| Configuration Kubernetes | Kustomize |
| GitOps | Argo CD |
| Déploiements progressifs | Argo Rollouts |
| Supervision | Prometheus, Grafana |
| Application de démonstration | Python, HTML |
| Gestion du code | Git, GitHub |

## 6. Organisation du dépôt

```text
DevOps-memo/
├── README.md
├── dimensionnement.md
│
├── apps/
│   └── demo-web/
│       ├── Dockerfile
│       ├── src/
│       └── k8s/
│           ├── blue-green/
│           ├── canary/
│           ├── ha/
│           └── overlays/
│               └── smartone/
│                   ├── blue-green/
│                   └── canary/
│
├── argocd/
│   ├── applications/
│   ├── install/
│   └── root-app.yaml
│
├── clusters/
│   └── parrot-home/
│       └── applications/
│
├── infrastructure/
│   ├── argo-rollouts/
│   ├── resources/
│   └── k3d/
│       └── parrot-ha/
│
└── docs/
├── architecture/
└── tests/
```

## 7. Principes de gestion du projet

- Maintenir la séparation entre SmartOne et Parrot-home.
- Vérifier les manifestes avant leur déploiement.
- Préserver l'historique des expérimentations.
- Documenter les versions et résultats réellement observés.
- Distinguer les architectures préparées des architectures effectivement déployées.
- Contrôler les modifications Git avant chaque publication.

## 8. Documentation

Les documents d'architecture sont regroupés dans `docs/architecture/`.

Les protocoles de validation sont regroupés dans `docs/tests/`.

Le dimensionnement des ressources est documenté dans `dimensionnement.md`.

## 9. Auteur

Moustaki Joma Alfred

Année universitaire : 2025-2026

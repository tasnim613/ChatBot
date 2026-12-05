# Dépendances du projet

Chaque bibliothèque installée directement dans le projet est justifiée et vérifiée avant installation.
Les versions exactes, y compris celles des dépendances indirectes, sont figées dans `requirements.txt`.

## Dépendances directes

| Bibliothèque | Version | Pourquoi | Vérifiée le | Dépôt officiel |
| --- | --- | --- | --- | --- |
| ollama | 0.6.5 | communiquer avec le modèle de langage local (Ollama) | 05/12/2026 | github.com/ollama/ollama-python |

## Dépendances indirectes

Installées automatiquement par `ollama` :

    ollama 0.6.5
    ├── httpx 0.29.0             envoi des requêtes HTTP au serveur Ollama
    │   ├── httpcore 1.0.9       couche bas niveau des connexions HTTP
    │   │   └── h11 0.16.0       lecture et écriture du protocole HTTP/1.1
    │   ├── anyio 4.16.0         gestion des opérations asynchrones
    │   ├── certifi 2026.11.20   certificats racine pour les connexions HTTPS
    │   └── idna 3.21            gestion des noms de domaine internationaux
    └── pydantic 2.14.4          validation du format des réponses
        ├── pydantic_core 2.50.5      moteur de validation (compilé)
        ├── annotated-types 0.8.0     contraintes sur les types
        ├── typing_extensions 4.16.0  fonctionnalités de typage récentes
        └── typing-inspection 0.4.5   analyse des types à l'exécution

Au total : 1 dépendance directe, 11 indirectes, soit 12 bibliothèques de code tiers.

## Vérifications de sécurité

- pip-audit : aucune vulnérabilité connue (05/12/2026)
- Dependabot : alertes activées sur le dépôt GitHub (05/12/2026)
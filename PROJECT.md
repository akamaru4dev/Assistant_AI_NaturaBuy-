# assistant_naturabuy

Objectifs et périmètre à définir.

## Journal d'avancement

### 2026-11-27 — Mission 001

- Audit du répertoire existant effectué. Il contenait `AGENTS.md` et
  `PROJECT.md`. Git 2.56.1 et Python 3.14.10 sont disponibles dans Termux.
- Dépôt Git local initialisé sur `main`. Aucun dépôt distant configuré.
- CLI 0.1.0 créée dans `src/` avec les commandes de version et de diagnostic.
  Le lancement utilise `PYTHONPATH=src`, sans installation de paquet.
- Tests exécutés avec `PYTHONPATH=src python -m unittest discover -s tests -v` :
  5 tests réussis en 0,227 s. Les commandes de version et de diagnostic ont
  également réussi sur Android aarch64.
- Le premier commit est bloqué par l'identité Git manquante. GitHub CLI est
  indisponible, donc l'état de son authentification reste indéterminé.
  Le dépôt GitHub privé `naturabuy-ai-manager` reste à créer après validation.

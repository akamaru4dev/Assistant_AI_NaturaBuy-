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

### Mission 002 — Classification locale

- Publication de la mission 001 confirmée sur GitHub. `main` et
  `origin/main` pointent sur `f7b00b576f424ba638001942d46201c95b50a786`.
- Ouverture de `feature/email-classification` pour classifier des messages
  synthétiques en local.
- Classificateur local et commande `classify --input` ajoutés. Les règles
  concurrentes déclenchent une vérification humaine. Les exemples sont
  synthétiques.
- `PYTHONPATH=src python -m unittest discover -s tests -v` exécuté sur Termux.
  Les 14 tests ont réussi en 0,275 s, dont les 5 tests de la mission 001.

### Mission 002B — Audit de classification

- Revue du moteur, de la CLI dans `__main__.py` et du diff par rapport à `main`.
- Les correspondances niées, anciennes ou citées déclenchent une vérification
  humaine. Les variantes nominales d'import/export sont reconnues. Une
  correspondance technique concurrente empêche un classement certain en vente.
- Les 17 tests ont réussi sur Termux en 0,272 s avec
  `PYTHONPATH=src python -m unittest discover -s tests -v`.

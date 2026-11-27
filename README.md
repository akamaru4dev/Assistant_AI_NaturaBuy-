# NaturaBuy AI Manager

La mission 001 fournit une CLI de diagnostic local. Elle utilise la bibliothèque
standard et requiert Python 3.10 ou plus récent et Git. Le développement commence
sur Android avec Termux, avec une migration prévue vers Raspberry Pi 5 puis vers
un PC fixe. Aucun nouvel abonnement ni installation de paquet Python n'est requis.

## Lancement

Depuis la racine du projet, dans un shell compatible POSIX comme celui de Termux.

```sh
PYTHONPATH=src python -m naturabuy_ai_manager --version
PYTHONPATH=src python -m naturabuy_ai_manager doctor
```

Le diagnostic affiche le système, l'architecture, la version de Python et la
présence de Git dans le `PATH`. Les codes de sortie sont `0` pour un succès, `1`
pour un prérequis manquant et `2` pour une erreur d'utilisation de la CLI.

## Tests

```sh
PYTHONPATH=src python -m unittest discover -s tests -v
```

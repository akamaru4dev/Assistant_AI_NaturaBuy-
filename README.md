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

## Classification locale

Crée un fichier JSON UTF-8 contenant au moins un champ texte exploitable,
`subject` (sujet) ou `body` (corps). Tu peux fournir les deux. Exemple synthétique.

```json
{"subject": "Nouvelle commande", "body": "Notification de démonstration."}
```

```sh
PYTHONPATH=src python -m naturabuy_ai_manager classify --input message.json
```

```json
{"category": "VENTE", "rule": "nouvelle_commande", "needs_review": false}
```

Les règles recherchent des expressions dans les deux champs. Si plusieurs
catégories correspondent, `category` vaut `null`, `rule` vaut
`regles_concurrentes` et `needs_review` vaut `true`. Si aucune règle ne
correspond, le résultat est `AUTRE`. Quand une expression reconnue apparaît
dans un passage marqué comme négatif, ancien ou cité, le résultat demande une
vérification humaine avec la règle `contexte_incertain`. Une classification produite retourne
`0`. Un fichier invalide, illisible ou de structure incorrecte retourne
`2` avec un message d'erreur sur la sortie d'erreur.

Les règles s'appuient sur des exemples synthétiques. La formulation réelle,
les négations et les messages cités peuvent entraîner des erreurs. Le module
Python expose `classify_message` dans `naturabuy_ai_manager.classification`.

## Tests

```sh
PYTHONPATH=src python -m unittest discover -s tests -v
```

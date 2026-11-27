"""Interface en ligne de commande locale."""

import argparse
import json
import platform
import shutil
import sys

from dataclasses import asdict
from pathlib import Path

from . import __version__
from .classification import classify_message

MIN_PYTHON = (3, 10)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="naturabuy-ai-manager")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="vérifier les prérequis locaux")
    classify = commands.add_parser("classify", help="classifier un message JSON local")
    classify.add_argument("--input", required=True, type=Path, help="fichier JSON UTF-8")
    args = parser.parse_args(argv)

    if args.command == "classify":
        return classify_file(args.input)
    return doctor()


def doctor():
    python_ok = sys.version_info[:2] >= MIN_PYTHON
    git_ok = shutil.which("git") is not None

    print(f"Système : {platform.system()} ({platform.machine()})")
    python_status = "OK" if python_ok else "Python 3.10 minimum requis"
    print(f"Python : {platform.python_version()} ({python_status})")
    print(f"Git : {'disponible' if git_ok else 'introuvable dans le PATH'}")

    if python_ok and git_ok:
        print("Diagnostic : prérequis satisfaits.")
        return 0

    print("Diagnostic : prérequis manquants.")
    return 1


def classify_file(path: Path) -> int:
    try:
        message = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        print("Erreur : fichier JSON UTF-8 invalide ou illisible.", file=sys.stderr)
        return 2

    try:
        result = classify_message(message)
    except ValueError as error:
        print(f"Erreur : {error}", file=sys.stderr)
        return 2

    print(json.dumps(asdict(result)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

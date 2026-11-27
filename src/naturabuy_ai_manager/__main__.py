"""Interface de diagnostic local."""

import argparse
import platform
import shutil
import sys

from . import __version__

MIN_PYTHON = (3, 10)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="naturabuy-ai-manager")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("command", choices=["doctor"], help="vérifier les prérequis locaux")
    parser.parse_args(argv)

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


if __name__ == "__main__":
    sys.exit(main())

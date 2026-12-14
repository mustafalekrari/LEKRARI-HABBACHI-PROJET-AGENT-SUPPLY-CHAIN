#!/usr/bin/env python
"""Lance tout le projet en une seule commande.

  python lancer.py              données → modèle → API → interface (navigateur)
  python lancer.py --verifier   mêmes étapes, puis tests, ruff, mypy, sans lancer les serveurs
  python lancer.py --sans-ui    données → modèle → API seule
  python lancer.py --rag        en plus : corpus du projet et index du RAG (TP7) avant l'API

Chaque étape n'est faite que si elle manque : un second lancement démarre en quelques secondes.
Les scripts lancer.sh (macOS, Linux) et lancer.ps1 (Windows) créent d'abord l'environnement
virtuel et installent les dépendances, puis appellent ce fichier.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

RACINE = Path(__file__).resolve().parent
DONNEES = RACINE / "data" / "supplygraph" / "Sales Order.csv"
MODELE = RACINE / "models" / "prevision.joblib"
INDEX_RAG = RACINE / "data" / "chroma"
PORT_API, PORT_UI = 8000, 8501


def etape(numero: int, titre: str) -> None:
    print(f"\n[{numero}/4] {titre}", flush=True)


def executer(*commande: str) -> None:
    resultat = subprocess.run([sys.executable, *commande], cwd=RACINE)
    if resultat.returncode != 0:
        raise SystemExit(f"Échec de : python {' '.join(commande)}")


def preparer(reentrainer: bool) -> None:
    etape(1, "Données réelles SupplyGraph")
    if DONNEES.is_file():
        print("  déjà présentes dans data/supplygraph/")
    else:
        executer("src/download_data.py")

    etape(2, "Modèle de prévision")
    if MODELE.is_file() and not reentrainer:
        print("  déjà entraîné : models/prevision.joblib (--reentrainer pour recommencer)")
    else:
        executer("src/train.py")


def preparer_rag() -> None:
    """TP7 : corpus (cours + documentation du projet), index ChromaDB, vérification d'Ollama."""
    print("\n[RAG] Corpus et index du TP7", flush=True)
    try:
        import chromadb  # noqa: F401
        import sentence_transformers  # noqa: F401
    except ImportError:
        raise SystemExit("Bibliothèques du RAG absentes : lancez bash lancer.sh --rag") from None
    executer("scripts/preparer_corpus.py")
    if INDEX_RAG.is_dir() and any(INDEX_RAG.iterdir()):
        print("  index déjà construit : data/chroma/ (python -m rag.ingest pour le mettre à jour)")
    else:
        executer("-m", "rag.ingest")
    subprocess.run([sys.executable, "verif_tp7.py"], cwd=RACINE)  # informatif : Ollama, modèles


def attendre_api(url: str, delai: float = 60.0) -> bool:
    fin = time.monotonic() + delai
    while time.monotonic() < fin:
        try:
            with urllib.request.urlopen(f"{url}/health", timeout=2) as reponse:  # noqa: S310
                if reponse.status == 200:
                    return True
        except OSError:
            time.sleep(0.5)
    return False


def servir(avec_ui: bool) -> int:
    etape(3, f"API FastAPI sur http://127.0.0.1:{PORT_API} (documentation : /docs)")
    processus = [
        subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "api.main:app", "--port", str(PORT_API)], cwd=RACINE
        )
    ]
    url_api = f"http://127.0.0.1:{PORT_API}"
    try:
        if not attendre_api(url_api):
            print("  l'API ne répond pas : voir les messages ci-dessus", file=sys.stderr)
            return 1
        print("  API prête")
        if avec_ui:
            etape(4, f"Interface Streamlit sur http://localhost:{PORT_UI}")
            env = {**os.environ, "SUPPLYCHAIN_API_URL": url_api}
            processus.append(
                subprocess.Popen(
                    [sys.executable, "-m", "streamlit", "run", "ui/app.py",
                     "--server.port", str(PORT_UI), "--server.headless", "true"],
                    cwd=RACINE, env=env,
                )
            )
            time.sleep(3)
            webbrowser.open(f"http://localhost:{PORT_UI}")
        print("\nTout tourne. Ctrl+C pour arrêter.", flush=True)
        while all(p.poll() is None for p in processus):
            time.sleep(1)
        return 1
    except KeyboardInterrupt:
        print("\nArrêt…")
        return 0
    finally:
        for p in processus:
            p.terminate()
        for p in processus:
            p.wait(timeout=10)


def verifier() -> int:
    etape(3, "Évaluation de l'agent sur le jeu d'or")
    executer("src/evaluate.py")
    etape(4, "Tests, couverture, ruff, mypy")
    executer("-m", "pytest", "-q", "--cov=api", "--cov-report=term-missing", "--cov-fail-under=95")
    executer("-m", "ruff", "check", ".")
    executer("-m", "mypy", "api")
    print("\nTout est vert.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--verifier", action="store_true", help="tests et qualité au lieu des serveurs")
    parser.add_argument("--sans-ui", action="store_true", help="lancer l'API seule")
    parser.add_argument("--reentrainer", action="store_true", help="réentraîner même si le modèle existe")
    parser.add_argument("--rag", action="store_true", help="préparer le corpus et l'index du RAG (TP7)")
    args = parser.parse_args(argv)
    preparer(args.reentrainer)
    if args.rag:
        preparer_rag()
    return verifier() if args.verifier else servir(not args.sans_ui)


if __name__ == "__main__":
    raise SystemExit(main())

"""La commande « supplychain » (TP6) : le paquet s'utilise sans connaître ses fichiers.

  supplychain --version
  supplychain demander "Le fournisseur du groupe S a 2 semaines de retard"
  supplychain prevoir SOS001L12P --horizon 4
  supplychain plan --horizon 4
  supplychain scenario greve --cible 1915 --duree 2
  supplychain serve [--host 127.0.0.1] [--port 8000]
  supplychain ui                    (API + interface React dans le navigateur)
"""
import argparse
import json
import sys
from typing import Any

from supplychain_app import __version__


def _service() -> Any:
    """Même raccord que l'API (api/model.py) : mêmes données, même modèle, mêmes réponses."""
    from api.model import load_service

    return load_service()


def _afficher(objet: object) -> None:
    print(json.dumps(objet, ensure_ascii=False, indent=2, default=float))


def _executer(action: Any) -> int:
    try:
        resultat = action(_service())
    except FileNotFoundError as erreur:
        print(erreur, file=sys.stderr)
        return 1
    except (KeyError, ValueError) as erreur:
        print(f"Requête refusée : {erreur.args[0] if erreur.args else erreur}", file=sys.stderr)
        return 2
    if isinstance(resultat, str):
        print(resultat)
    else:
        _afficher(resultat)
    return 0


def _demander(args: argparse.Namespace) -> int:
    return _executer(lambda s: s.demander(" ".join(args.question))["texte"])


def _prevoir(args: argparse.Namespace) -> int:
    return _executer(lambda s: s.prevoir(args.produit, args.horizon))


def _plan(args: argparse.Namespace) -> int:
    return _executer(lambda s: s.planifier(args.horizon)["indicateurs"])


def _scenario(args: argparse.Namespace) -> int:
    return _executer(
        lambda s: s.simuler(args.type, args.cible, args.duree, args.intensite, args.horizon)
    )


def _servir(args: argparse.Namespace) -> int:
    import uvicorn

    uvicorn.run("api.main:app", host=args.host, port=args.port)
    return 0


def _interface(args: argparse.Namespace) -> int:
    """La page React est servie par l'API : on lance l'API et on ouvre le navigateur."""
    import threading
    import webbrowser

    url = f"http://{args.host}:{args.port}"
    threading.Timer(2.0, webbrowser.open, args=(url,)).start()
    return _servir(args)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="supplychain", description="Agent de planification de la chaîne d'approvisionnement."
    )
    parser.add_argument("--version", action="version", version=f"supplychain-agent {__version__}")
    commandes = parser.add_subparsers(dest="commande", required=True)

    demander = commandes.add_parser("demander", help="pose une question à l'agent, sans serveur")
    demander.add_argument("question", nargs="+")
    demander.set_defaults(fonction=_demander)

    prevoir = commandes.add_parser("prevoir", help="prévision de la demande d'un produit")
    prevoir.add_argument("produit")
    prevoir.add_argument("--horizon", type=int, default=4)
    prevoir.set_defaults(fonction=_prevoir)

    plan = commandes.add_parser("plan", help="plan de production multi-usines")
    plan.add_argument("--horizon", type=int, default=4)
    plan.set_defaults(fonction=_plan)

    scenario = commandes.add_parser("scenario", help="perturbation et plans de repli")
    scenario.add_argument("type", choices=["retard_fournisseur", "greve", "pic_demande"])
    scenario.add_argument("--cible", default="tous", help="groupe (S, P, A, M, E), usine, ou tous")
    scenario.add_argument("--duree", type=int, default=2)
    scenario.add_argument("--intensite", type=float, default=1.0)
    scenario.add_argument("--horizon", type=int, default=4)
    scenario.set_defaults(fonction=_scenario)

    servir = commandes.add_parser("serve", help="lance l'API")
    servir.add_argument("--host", default="127.0.0.1")
    servir.add_argument("--port", type=int, default=8000)
    servir.set_defaults(fonction=_servir)

    interface = commandes.add_parser("ui", help="lance l'API et ouvre l'interface React")
    interface.add_argument("--host", default="127.0.0.1")
    interface.add_argument("--port", type=int, default=8000)
    interface.set_defaults(fonction=_interface)

    args = parser.parse_args(argv)
    return int(args.fonction(args))

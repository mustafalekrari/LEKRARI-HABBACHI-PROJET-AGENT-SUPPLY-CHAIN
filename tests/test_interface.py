"""L'interface React (frontend/) construite dans ui/web/ et servie par l'API à la racine.

La logique d'affichage est testée côté JavaScript par vitest (frontend/src/format.test.ts) ;
ici on vérifie que la page est livrée, qu'elle n'écrase aucune route de l'API, et qu'elle
appelle bien les routes qui existent.
"""
import re
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.main import PAGE, monter_interface

RACINE = Path(__file__).resolve().parents[1]


def test_page_construite_et_versionnee():
    """ui/web/ est commité : le professeur n'a pas besoin de Node pour voir la page."""
    assert (PAGE / "index.html").is_file(), "lancez : cd frontend && npm ci && npm run build"
    assert list((PAGE / "assets").glob("index-*.js")) and list((PAGE / "assets").glob("index-*.css"))


def test_la_racine_sert_la_page(api):
    r = api.get("/")
    assert r.status_code == 200 and 'id="racine"' in r.text
    script = re.search(r'src="\./(assets/index-[^"]+\.js)"', r.text).group(1)
    assert api.get(f"/{script}").status_code == 200


def test_les_routes_de_l_api_restent_prioritaires(api):
    assert api.get("/health").json()["status"] == "ok"
    assert api.get("/docs").status_code == 200
    assert api.post("/agent", json={"question": "plan de production"}).json()["intention"] == "plan"


def test_la_page_appelle_les_routes_existantes(api):
    """Chaque route utilisée dans frontend/src/api.ts répond (pas de 404 caché derrière la page)."""
    source = (RACINE / "frontend" / "src" / "api.ts").read_text(encoding="utf-8")
    routes = set(re.findall(r'appeler<\w+>\("(/[a-z]+)"', source))
    assert routes == {"/health", "/reseau", "/prevision", "/plan", "/scenario", "/agent"}
    chemins = {r.path for r in api.app.routes}
    assert routes <= chemins


def test_sans_page_construite_l_api_fonctionne_seule(tmp_path):
    application = FastAPI()
    assert monter_interface(application, tmp_path) is False
    assert TestClient(application).get("/").status_code == 404
    (tmp_path / "index.html").write_text("<div id=racine></div>", encoding="utf-8")
    assert monter_interface(FastAPI(), tmp_path) is True

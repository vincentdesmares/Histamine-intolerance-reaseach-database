"""Valide hors ligne et prépare les données des parcours de l’Atlas Histamine."""

from __future__ import annotations

import json
from datetime import date
import math
import re
from pathlib import Path
from urllib.parse import urlsplit

if __package__:
    from . import veille
    from .explorer import rows
else:
    import veille
    from explorer import rows


def text_fields(item, fields, label):
    for field in fields.split():
        if not isinstance(item.get(field), str) or not item[field].strip():
            raise ValueError(f"{label} — champ {field} absent ou vide")


def check_entries(items, label, fields):
    if not isinstance(items, list) or not items:
        raise ValueError(f"{label} — liste vide ou absente")
    seen = set()
    for i, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise ValueError(f"{label} — entrée {i} invalide")
        uid = item.get("id")
        if not isinstance(uid, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", uid) or uid in seen:
            raise ValueError(f"{label} — identifiant invalide ou répété {uid!r}")
        seen.add(uid)
        text_fields(item, fields, f"{label} ({uid})")
    return seen


def foods(path):
    items = rows(path)
    check_entries(items, path.name, "aliment categorie n unite statut moyenne conservation "
                  "preparation limites provenance source")
    for item in items:
        uid = item["id"]
        source = urlsplit(item["source"])
        if (source.scheme != "https" or not source.hostname or source.username is not None
                or re.search(r"\s", item["source"])):
            raise ValueError(f"{uid} — URL source invalide")
        if item["unite"] not in ("mg/kg", "mg/L") or not re.fullmatch(r"[1-9][0-9]*", item["n"]):
            raise ValueError(f"{uid} — unité ou effectif invalide")
        item["n"] = int(item["n"])
        status = item["statut"]
        lo, mean, hi = item.get("minimum"), item["moyenne"], item.get("maximum")
        if status == "non_detecte":
            if (lo, mean, hi) != ("", "ND", ""):
                raise ValueError(f"{uid} — valeurs incompatibles avec une non-détection")
        elif status in ("mesure", "incoherent"):
            for value in ((mean, hi) if lo == "ND" else (lo, mean, hi)):
                if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value or ""):
                    raise ValueError(f"{uid} — teneur invalide {value!r}")
        else:
            raise ValueError(f"{uid} — statut inconnu {status!r}")

        # Les valeurs contestées restent consultables dans le CSV source uniquement.
        if status != "mesure":
            item.update(minimum=None, moyenne=None, maximum=None)
            continue
        low = None if lo == "ND" else float(lo)
        avg, high = float(mean), float(hi)
        # Une mesure ne peut dépasser le total, même avec l’arrondi de la moyenne.
        rounding = 0.5 * 10 ** -len(mean.partition(".")[2])
        if (not math.isfinite(high) or high <= 0 or (low is not None and low > avg) or avg > high
                or high > (avg + rounding) * item["n"]):
            raise ValueError(f"{uid} — moyenne ou bornes incohérentes")
        item.update(minimum=low, moyenne=avg, maximum=high)
    return items


def references(item, field):
    values = item.get(field)
    if (not isinstance(values, list) or not values or not all(isinstance(v, str) for v in values)
            or len(set(values)) != len(values)):
        raise ValueError(f"{item['id']} — liste {field} absente, invalide ou avec doublons")
    return values


def check_articles(root, routes, item):
    for name in references(item, "fiches"):
        path = root / name
        if (Path(name).is_absolute() or ".." in Path(name).parts or path.suffix != ".md"
                or not path.is_file()
                or not path.resolve().is_relative_to(root.resolve())
                or (routes is not None and name not in routes)):
            raise ValueError(f"{item['id']} — fiche introuvable ou non publiée {name!r}")


def check_paths(data, root, routes):
    if not isinstance(data, dict):
        raise ValueError("Format de parcours.json invalide")
    hypotheses = check_entries(data.get("hypotheses"), "hypothèses", "nom soutien limite manque")
    if len(hypotheses) < 2:
        raise ValueError("Le comparateur exige au moins deux hypothèses")
    nodes = check_entries(data.get("noeuds"), "nœuds", "nom role limite hypothese")
    check_entries(data.get("symptomes"), "symptômes", "nom repere noter")
    if len(nodes) != 9:
        raise ValueError("La carte prévoit neuf emplacements de nœuds")
    for item in data["noeuds"] + data["hypotheses"] + data["symptomes"]:
        check_articles(root, routes, item)
    for node in data["noeuds"]:
        if node["hypothese"] not in hypotheses:
            raise ValueError(f"{node['id']} — hypothèse inconnue {node['hypothese']!r}")
    for symptom in data["symptomes"]:
        for uid in references(symptom, "hypotheses"):
            if uid not in hypotheses:
                raise ValueError(f"{symptom['id']} — hypothèse inconnue {uid!r}")

    links = data.get("liens")
    if not isinstance(links, list) or not links:
        raise ValueError("Liste de liens vide ou absente")
    seen = set()
    for i, link in enumerate(links, 1):
        if not isinstance(link, dict):
            raise ValueError(f"Lien {i} invalide")
        text_fields(link, "de vers type legende", f"Lien {i}")
        start, end = link["de"], link["vers"]
        if (link["type"] not in ("source", "degradation", "hypothese")
                or start not in nodes or end not in nodes or start == end or (start, end) in seen):
            raise ValueError(f"Lien {start} → {end} invalide ou répété")
        seen.add((start, end))


def diets(root, routes, food_ids):
    items = json.loads((root / "data/regimes.json").read_text(encoding="utf-8"))
    ids = check_entries(items, "régimes", "nom nature principe repere limite")
    if "sighi" not in ids:
        raise ValueError("Régime SIGHI absent")
    for item in items:
        check_articles(root, routes, item)
        for doc in item.get("documents", []):
            text_fields(doc, "nom version url", item["id"])
            url = urlsplit(doc["url"])
            if (url.scheme != "https" or not url.hostname or url.username
                    or not url.path.endswith(".pdf") or re.search(r"\s", doc["url"])):
                raise ValueError(f"{item['id']} — document invalide")
        for example in item.get("exemples", []):
            text_fields(example, "aliment lecture", item["id"])
            if (example["aliment"] not in food_ids or type(example.get("page")) is not int
                    or example["page"] <= 0):
                raise ValueError(f"{item['id']} — exemple ou page invalide")
    return items


def screening(root, watch):
    # Le relevé du robot reste intact. Le journal conserve les décisions des éditions antérieures.
    decisions = {}
    for entry in rows(root / "revue/tri-veille.tsv"):
        text_fields(entry, "id date decision lecture motif", "tri de veille")
        key = entry["id"]
        veille.url(key)
        date.fromisoformat(entry["date"])
        if key in decisions or entry["decision"] not in {
            "analyse", "contexte", "hors_champ", "cite", "registre", "incertain"
        }:
            raise ValueError(f"{key} — tri répété ou décision inconnue")
        if (entry["decision"] == "registre") != key.startswith("NCT"):
            raise ValueError(f"{key} — type de source incohérent")
        decisions[key] = entry
    for candidate in watch["candidats"]:
        candidate["tri"] = decisions.get(candidate["id"])


def build_tools(root: Path, routes: dict | None) -> dict:
    """Sans MkDocs, contrôler les fiches du dépôt indépendamment de la navigation."""
    folder = root / "data"
    paths = json.loads((folder / "parcours.json").read_text(encoding="utf-8"))
    check_paths(paths, root, routes)
    watch = json.loads((folder / "veille.json").read_text(encoding="utf-8"))
    veille.validate(watch)
    screening(root, watch)
    food = foods(folder / "aliments.csv")
    regimes = diets(root, routes, {row["id"] for row in food})
    return dict(aliments=food, parcours=paths, veille=watch, regimes=regimes)


if __name__ == "__main__":
    try:
        tools = build_tools(Path(__file__).resolve().parents[1], None)
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"Parcours — {error}")
    print(f"Parcours vérifiés, {len(tools['aliments'])} fiches alimentaires.")

"""Construit l’index public à partir des seules pages et données publiées."""

from __future__ import annotations

import csv
import re
from pathlib import Path
from textwrap import shorten


GROUPS = {
    "README.md": "Synthèse clinique",
    "synthese-clinique": "Synthèse clinique",
    "dossier-de-recherche": "Dossier de recherche",
    "methode-de-recherche.md": "Méthode",
    "revue": "Relecture",
    "annexes": "Données",
}

# Quelques introductions dépendent des chapitres précédents ou commencent par
# un tableau. Donner à ces fiches un résumé compréhensible hors contexte.
SUMMARIES = {
    "recherche-referentiels.md": "Comment retrouver les citations de la SIGHI ? Requêtes, tri des notices et limites des recherches régionales.",
    "referentiels-internationaux.md": "Qui cite la SIGHI ? Du protocole australien RPAH aux guides asiatiques sur l’urticaire, que peut-on en déduire sur les intolérances ?",
    "regime-sighi.md": "Comment lire les notes de compatibilité de la SIGHI et les comparer aux teneurs mesurées ? Accès aux deux documents en français.",
    "veille-alimentation.md": "Le premier tri de la veille identifie six publications à approfondir et quatre essais à suivre. Que peut-on en conclure sur les régimes ?",
    "migraine-hormones.md": "Le repas précède-t-il les premiers signes de la migraine ? Que nous apprennent le cycle et la grossesse sur les marqueurs sanguins ?",
    "allergie-attentes.md": "Une allergie peut se manifester par des troubles digestifs seuls. Une réaction au placebo mérite aussi une interprétation prudente.",
    "alimentation-v2.md": "Comment distinguer les effets des FODMAP et de l’histamine ? Quels risques et contraintes accompagnent les restrictions ?",
    "03-resultat-qui-casse-le-modele.md": "Que peut nous apprendre une expérience menée chez des souris sans DAO sur les symptômes humains ?",
    "08-production-endogene-hdc.md": "Comment le corps fabrique l’histamine et pourquoi sa production locale reste difficile à mesurer.",
    "10-hnmt.md": "La DAO et la HNMT agissent à des endroits différents. Quel rôle joue le transport de l’histamine dans les cellules ?",
    "11-terrains.md": "La tryptasémie alpha héréditaire, l’activation des mastocytes et les limites des associations rapportées.",
    "12-substrats.md": "Le rôle de l’histidine et de la vitamine B6 dans la production d’histamine.",
    "13-voie-par-voie.md": "Tableau comparatif des mécanismes proposés, des observations et des questions encore ouvertes.",
    "15-contradictions.md": "Quatre questions sur l’hypermobilité, l’urticaire, l’exercice et l’histamine produite par le corps.",
    "16-sources-chinoises.md": "Publications en chinois et en anglais, travaux sur MRGPRX2 et normes alimentaires sur le poisson.",
    "18-solidite-de-la-litterature.md": "Comment les choix de mesure, les financements et les écarts entre publications influencent la lecture des résultats.",
    "21-experience-proposee.md": "Projet d’étude clinique destiné à distinguer les réactions à l’histamine des réactions au placebo.",
    "22-audit-des-sources-mondiales.md": "Rapports d’agences, prépublications et bases nationales. Quelles sources ont pu échapper aux recherches ?",
    "23-questions-ouvertes.md": "Les incertitudes à examiner à partir des données existantes et les questions qui exigent de nouvelles études.",
    "24-methode-sources-limites.md": "Comment les publications ont été recherchées et quelles bases restent à explorer.",
    "methode-de-recherche.md": "Méthode proposée pour sélectionner les études et évaluer les preuves. Son application au dossier reste partielle.",
    "tableaux-donnees.md": "Études clés, suivi des essais enregistrés et données sur les médicaments, avec les fichiers CSV à télécharger.",
    "adjudication.md": "Comparaison des vérifications effectuées à partir de phrases aux chiffres masqués et des sources seules.",
    "passe-A-chiffres-masques.md": "Échantillon d’affirmations dont les chiffres ont été masqués pour les retrouver dans les sources.",
}

# Le texte des liens est utile à la recherche. Leur destination ne doit pas
# apparaître dans les extraits. Les DOI peuvent contenir des parenthèses.
LINK = re.compile(r"!?\[([^\]\n]+)\]\((?:[^()\n]|\([^()\n]*\))*\)")
SKIP = (
    ">", "Précédent :", "Suivant :", "[Sommaire]", "Synthèse clinique, partie ",
    "Dossier de recherche, partie ", "État au ", "Mise à jour ciblée du ", "Version 1 du ",
)


def plain(text: str) -> str:
    text = LINK.sub(r"\1", text)
    text = re.sub(r"https?://\S+|\|", " ", text).replace("*", "").replace("`", "")
    return " ".join(text.split())


def article(source: str, url: str, markdown: str) -> dict:
    """Récupère le titre et le contenu éditorial sans les menus ni les exemples de code."""
    group = GROUPS[source.split("/", 1)[0]]
    heading, _, body = markdown.partition("\n")
    title = plain(re.sub(r"^#\s+(?:\d+\s*[.—–-]\s*)?", "", heading))
    body = re.sub(r"<!--.*?-->|^```.*?^```[^\n]*", "", body, flags=re.DOTALL | re.MULTILINE)
    if source == "README.md":
        body = re.sub(r"^.*\[atlas\].*$", "", body, flags=re.MULTILINE)
        # Le sommaire de l’accueil ferait ressortir cette page pour chaque sujet.
        body = re.sub(r"^## Sommaire$.*?(?=^## |\Z)", "", body, flags=re.DOTALL | re.MULTILINE)
    paragraphs = []
    excerpt = SUMMARIES.get(Path(source).name, "")
    for block in re.split(r"\n\s*\n", body.strip()):
        if block.startswith(SKIP) or block == "---":
            continue
        # Les tables générées des annexes répètent les études et les liens.
        if group == "Données" and block.startswith("|"):
            continue
        text = plain(block.lstrip("#- "))
        paragraphs.append(text)
        if not excerpt and not block.startswith(("#", "|")):
            excerpt = shorten(text, width=165, placeholder="…")
            if excerpt.endswith("…"):
                # S’arrêter à une phrase entière si possible.
                complete = re.match(r".{42,}[.!?](?= )", excerpt)
                if complete:
                    excerpt = complete.group()
    return dict(id=source, url=url, title=title, group=group, text=" ".join(paragraphs),
                excerpt=excerpt or title)


def rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t" if path.suffix == ".tsv" else ","))


def publication_url(identifier: str) -> str:
    if identifier.startswith("PMID:"):
        return f"https://pubmed.ncbi.nlm.nih.gov/{identifier[5:]}/"
    if identifier.startswith("PMC"):
        return f"https://pmc.ncbi.nlm.nih.gov/articles/{identifier}/"
    if identifier.startswith("DOI:"):
        return f"https://doi.org/{identifier[4:]}"
    raise ValueError(f"Identifiant de publication inconnu {identifier!r}")


def build_index(root: Path, routes: dict[str, str]) -> dict:
    """Les identifiants des fiches sont leurs chemins dans le dépôt, indépendants du site."""
    articles = [article(name, url, (root / name).read_text(encoding="utf-8"))
                for name, url in routes.items()]
    studies = rows(root / "data/etudes.csv")
    trials = rows(root / "data/essais-cliniques.csv")
    findings = rows(root / "revue/conclusions.tsv")
    sources = {r["id"]: r for r in rows(root / "revue/etudes.tsv")}
    claims = {r["id"]: r["fichier:ligne"].rsplit(":", 1)[0] for r in rows(root / "revue/registre.tsv")}

    for study in studies:
        study["url"] = publication_url(study["identifiant"])
    for trial in trials:
        trial["id"] = trial["nct_ou_registre"]
    for row in studies + trials:
        row["fiches_liees"] = [p.strip() for p in row["fiches_liees"].split(";") if p.strip()]
    for finding in findings:
        finding["sources"] = [sources[i] for i in finding["etudes"].split()]
        paths = (claims[i] for i in finding["affirmations"].split())
        finding["fiches_liees"] = list(dict.fromkeys(paths))

    for row in studies + trials + findings:
        for path in row["fiches_liees"]:
            if path not in routes:
                raise ValueError(f"{row['id']} renvoie à une fiche absente du site ({path})")
    return dict(articles=articles, studies=studies, trials=trials, findings=findings)

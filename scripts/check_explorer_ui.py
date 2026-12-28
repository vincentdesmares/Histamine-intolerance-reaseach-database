"""Test facultatif du dossier public sous Chromium via Playwright."""

import argparse
import re
import shutil
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, expect

PREFIX = "/Histamine-intolerance-reaseach-database/"


@contextmanager
def serve(value):
    root = Path(value).resolve()
    if root.name == "index.html":
        root = root.parent
    assert (root / "index.html").exists(), root

    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            if not self.path.startswith(PREFIX):
                self.send_error(404)
                return
            self.path = self.path[len(PREFIX) - 1:]
            try:
                super().do_GET()
            except (BrokenPipeError, ConnectionResetError):
                # Chromium peut annuler le chargement d’une police en changeant de page.
                pass

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), lambda *a: Handler(*a, directory=str(root))) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield f"http://127.0.0.1:{server.server_port}{PREFIX}"
        finally:
            server.shutdown()


def check_tools(page, base):
    el = page.locator
    workspace = el("#workspace")

    def open_tool(name):
        workspace.locator(f'nav a[href="#{name}"]').click()
        expect(workspace).to_be_visible()

    def check_width():
        # Un tableau peut défiler dans son cadre, pas la page entière.
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), page.url

    el('#outils a[href="#carte"]').click()
    expect(workspace).to_be_visible()
    expect(workspace.locator('a.node[href="#carte/microbiote"]')).to_be_visible()
    workspace.locator('a.node[href="#carte/dao"]').click()
    expect(el("#node-detail")).to_contain_text("DAO")
    expect(el('#node-detail a[href*="revue/fiabilite-dao/"]').first).to_be_visible()
    check_width()
    print("Carte des mécanismes et renvoi à la fiche DAO OK")

    page.goto(base + "#aliments/fromage")
    page.reload()
    expect(workspace).to_be_visible()
    food, portion = el("#food-detail"), el("#portion")
    expect(food).to_contain_text("Fromage")
    expect(portion).to_have_attribute("type", "number")
    portion.fill("30")
    expect(el("#estimate")).to_contain_text("0,993")
    expect(el("#estimate")).to_contain_text("11,696")
    check_width()
    search, status = el("#food-search"), el("#food-status")
    results = el("#food-list a")
    for query, label, value in (("oeuf", "Œuf", "non_detecte"), ("choucroute", "Choucroute", "incoherent")):
        search.fill("")
        status.select_option(value)
        expect(el('#food-list a[href="#aliments/fromage"]')).to_have_count(0)
        search.fill(query)
        expect(results.first).to_contain_text(label, ignore_case=True)
        expect(food).to_contain_text(label, ignore_case=True)
        expect(portion).to_have_count(0)
    status.select_option("mesure")
    expect(results).to_have_count(0)
    search.fill("vin")
    expect(food).to_contain_text("Vin")
    expect(food).to_contain_text("mL")
    expect(portion).to_be_visible()
    portion.fill("100")
    expect(el("#estimate")).to_contain_text("0,363")
    portion.fill("-10")
    expect(el("#estimate")).to_contain_text("quantité positive")
    search.fill("aucunXYZ")
    expect(results).to_have_count(0)
    expect(portion).to_be_hidden()
    print("Aliments, portions, unités et exclusions du calcul OK")

    el('#food-tabs a[href="#regimes/sighi"]').click()
    guide = el("#diet-detail")
    expect(guide.locator("h2")).to_have_text("Régime SIGHI")
    expect(guide.locator(".diet-docs a")).to_have_count(2)
    expect(guide.locator(".diet-docs a").first).to_have_attribute(
        "href", re.compile(r"^https://www\.mastzellaktivierung\.info/downloads/.+\.pdf$"))
    expect(guide.locator(".diet-docs a").last).to_have_attribute(
        "href", re.compile(r"^https://www\.histaminintoleranz\.ch/downloads/.+\.pdf$"))
    expect(guide).to_contain_text("ne correspond pas à 2 mg")
    check_width()
    el('#diets a[href="#regimes/fodmap"]').click()
    expect(guide.locator("h2")).to_contain_text("FODMAP")
    expect(guide.locator(".diet-docs a")).to_have_count(0)
    page.go_back()
    expect(guide.locator("h2")).to_have_text("Régime SIGHI")
    guide.locator('a[href="#aliments/banane"]').click()
    expect(food).to_contain_text("Banane")
    expect(food).to_contain_text("Non détectée")
    expect(portion).to_have_count(0)
    food.locator(".diet-link").click()
    page.reload()
    expect(guide.locator("h2")).to_have_text("Régime SIGHI")
    print("Régime SIGHI, PDF officiels, historique et mesures par aliment OK")

    el('#diets a[href="#regimes/rpah"]').click()
    expect(guide).to_contain_text("β-phényléthylamine")
    guide.locator('a[href="#referentiels/rpah"]').click()
    detail, refs = el("#ref-detail"), el("#ref-list a")
    expect(detail.locator("h2")).to_contain_text("Royal Prince Alfred")
    expect(detail).to_contain_text("48,5")
    expect(detail.locator("a[target=_blank]")).to_have_attribute(
        "href", "https://pmc.ncbi.nlm.nih.gov/articles/PMC13666893/")
    expect(el('#food-tabs a[aria-current="page"]')).to_have_attribute("href", "#referentiels")
    expect(el('#workspace nav a[aria-current="page"]')).to_have_attribute("href", "#aliments")
    check_width()
    country, mention = el("#ref-country"), el("#ref-mention")
    country.select_option("Nouvelle-Zélande")
    expect(detail.locator("h2")).to_contain_text("ASCIA")
    mention.select_option("cite")
    expect(refs).to_have_count(0)
    expect(detail).to_be_hidden()
    expect(el("#ref-count")).to_contain_text("Aucun résultat")
    el("#ref-reset").click()
    expect(country).to_have_value("")
    expect(mention).to_have_value("")
    mention.select_option("cite")
    expect(el('#ref-list a[href="#referentiels/soins-domicile"]')).to_be_visible()
    el('#ref-list a[href="#referentiels/amines-vegetales"]').click()
    expect(detail).to_contain_text("Fiche citée")
    expect(el('#ref-list a[href="#referentiels/sighi"]')).to_have_count(0)
    page.go_back()
    expect(detail).to_contain_text("Liste citée")
    expect(detail.locator('a[href="#regimes/sighi"]')).to_be_visible()
    mention.select_option("Liste citée")
    el("#ref-type").select_option("Revue narrative")
    expect(detail.locator("h2")).to_contain_text("Fuchs")
    expect(detail).to_contain_text("2021")
    el("#ref-reset").click()
    expect(el("#ref-type")).to_have_value("")
    mention.select_option("Site cité")
    country.select_option("Espagne")
    expect(detail.locator("h2")).to_contain_text("Comas-Basté")
    expect(detail).to_contain_text("118")
    check_width()
    el("#ref-method").click()
    for path in ("tri-referentiels.tsv", "journal-international.tsv", "requetes-referentiels.json"):
        expect(el(f'article a[href$="{path}"]').first).to_be_visible()
    check_width()
    el('aside a[href$="#referentiels"]').click()
    expect(detail).to_be_visible()
    country.select_option("Brésil")
    el("#ref-type").select_option("Revue systématique des teneurs")
    expect(detail).to_contain_text("343 types")
    el("#ref-reset").click()
    country.select_option("Chine")
    el("#ref-subject").select_option("Urticaire")
    el("#ref-search").fill("consensus")
    expect(detail.locator("h2")).to_contain_text("Consensus chinois")
    expect(detail).to_contain_text("Non citée")
    check_width()
    page.reload()
    expect(detail.locator("h2")).to_contain_text("Consensus chinois")
    expect(detail.locator("a[target=_blank]")).to_have_attribute("href", "https://doi.org/10.35541/cjd.20230004")
    detail.locator('a[href="revue/referentiels-internationaux/"]').click()
    expect(el("article h1")).to_contain_text("Référentiels internationaux")
    expect(el('article a[href$="data/referentiels.json"]')).to_be_visible()
    check_width()
    el('aside a[href$="#referentiels"]').click()
    expect(detail).to_be_visible()
    print("Référentiels par pays, mentions SIGHI, RPAH, historique et sources OK")

    open_tool("hypotheses")
    left, right = el("#left"), el("#right")
    comparison = el("#comparison")
    for current, other in ((left, right), (right, left)):
        # Une option identique peut être absente, désactivée ou corrigée à la sélection.
        duplicate = other.input_value()
        if current.locator(f'option[value="{duplicate}"]:enabled').count():
            current.select_option(duplicate)
        expect(current).not_to_have_value(other.input_value())
        choice = next(v for v in ("dao", "microbiote", "mastocytes")
                      if v not in (current.input_value(), other.input_value()))
        current.select_option(choice)
        expect(comparison).to_contain_text(choice, ignore_case=True)
    expect(comparison).to_contain_text("limite", ignore_case=True)
    expect(comparison.locator("a").nth(1)).to_be_visible()
    check_width()
    print("Comparaison de deux hypothèses distinctes et liens OK")

    open_tool("symptomes")
    symptom = el("#symptom-detail")
    for key, text, article in (("migraine", "CGRP", "migraine-hormones"),
                               ("digestion", "allergie", "allergie-attentes")):
        workspace.locator(f'[data-symptom="{key}"]').click()
        expect(workspace).to_contain_text(re.compile(r"\b15\b.*\b112\b", re.S), use_inner_text=True)
        expect(symptom).to_contain_text(text, use_inner_text=True)
        expect(symptom.locator(f'a[href*="revue/{article}/"]').first).to_be_visible()
        if key == "migraine":
            expect(symptom.locator('a[href="#hypotheses/nerfs+hormones"]')).to_be_visible()
        check_width()
    print("Symptômes, avertissement d’urgence et références OK")

    open_tool("chronologie")
    year_search = el("#year-search")
    year_search.fill("van Odijk")
    study = el('#timeline a[href^="#etudes/"]').first
    expect(el("#timeline")).to_contain_text("van Odijk")
    check_width()
    study.click()
    expect(el("dialog")).to_be_visible()
    expect(el("dialog")).to_contain_text("van Odijk")
    page.keyboard.press("Escape")
    expect(el("dialog")).to_be_hidden()
    expect(year_search).to_be_visible()
    expect(year_search).to_have_value("van Odijk")
    expect(el("#timeline")).to_contain_text("van Odijk")
    print("Chronologie et conservation de la recherche après fermeture OK")

    open_tool("veille")
    decisions = el("#watch-decision")
    if decisions.locator('option[value="analyse"]').count():
        decisions.select_option("analyse")
        expect(el("#candidates .screened").first).to_contain_text("Retenue pour le bilan")
        el("#watch-origin").select_option("ClinicalTrials.gov")
        expect(el("#candidates a")).to_have_count(0)
        decisions.select_option("")
    el("#watch-origin").select_option("ClinicalTrials.gov")
    trials = el('#candidates a[href^="https://clinicaltrials.gov/"]')
    expect(el('#candidates a[href*="pubmed.ncbi.nlm.nih.gov"]')).to_have_count(0)
    if not trials.count():
        expect(el("#watch-count")).to_contain_text("Aucun résultat")
        print("Veille sans nouvel essai à examiner OK")
        return
    expect(trials.first).to_be_visible()
    # La sélection des essais change à chaque actualisation de la veille.
    url = trials.first.get_attribute("href")
    identifier = re.search(r"NCT\d+", url)
    assert identifier, url
    el("#watch-search").fill("aucunXYZ")
    expect(trials).to_have_count(0)
    el("#watch-search").fill(identifier.group())
    expect(trials.first).to_have_attribute("href", url)
    check_width()
    print("Veille, filtre par registre et recherche d’un essai OK")


def check(page, base):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append(str(r.status) + " " + r.url) if r.status >= 400 else None)
    page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
    page.set_default_timeout(8000)
    page.goto(base)
    el = page.locator
    cards = el("#results .result")
    query = el("#query")
    modal = el("dialog")

    def navigate(view):
        if el("#nav").get_by_text("Études", exact=True).is_hidden() and view != "favoris":
            el(".menu").click()
        el(f'[data-nav="{view}"]').click()
        page.wait_for_url(base + "#" + view)
        expect(el("#browse")).to_be_visible()

    expect(el("#topics .theme").first).to_be_visible()
    el('.theme[href="#theme/alimentation"]').click()
    expect(el("#heading")).to_have_text("Alimentation")
    el('#filters [name=group]').select_option(label="Synthèse clinique")
    assert cards.count() >= 1
    assert all(t == "Synthèse clinique" for t in cards.locator(".tag").all_text_contents())
    el("#results a[href*='05-alimentation']").click()
    expect(el("article h1")).to_contain_text("Alimentation")
    el(".path [data-save]").click()
    expect(el(".path [data-save]")).to_have_attribute("aria-pressed", "true")
    page.reload()
    expect(el(".path [data-save]")).to_have_attribute("aria-pressed", "true")
    navigate("favoris")
    expect(cards).to_have_count(1)
    expect(cards.first).to_contain_text("Alimentation")
    print("Thème, fiche, persistance des favoris OK")

    navigate("etudes")
    expect(el("#heading")).to_have_text("Études clés")
    el(".skip").focus()
    page.keyboard.press("Enter")
    expect(el("#heading")).to_have_text("Études clés")
    el('#filters [name=voie_etudiee]').select_option(label="DAO sérique")
    el('#filters [name=annee]').select_option(label="2023")
    query.fill("suede")
    expect(cards).to_have_count(1)
    cards.first.locator("a").click()
    expect(modal).to_be_visible()
    expect(modal).to_contain_text("van Odijk")
    expect(modal).to_contain_text("Limites")
    assert modal.locator('a[href^="https://pubmed.ncbi.nlm.nih.gov/"]').count() == 1
    el("#action [data-save]").click()
    page.keyboard.press("Escape")
    expect(modal).to_be_hidden()
    expect(query).to_have_value("suede")
    expect(cards).to_have_count(1)
    expect(cards.locator("[data-save]")).to_have_attribute("aria-pressed", "true")
    print("Filtres combinés, étude, fermeture par Échap OK")

    navigate("essais")
    el('#filters [name=status]').select_option(label="Recrutement en cours")
    expect(cards.first).to_be_visible()
    assert all("Recrutement en cours" in t for t in cards.locator(".tag").all_text_contents())
    query.fill("aucunXYZ")
    expect(el(".empty h2")).to_have_text("Aucun résultat")
    el("#reset").click()
    query.fill("NCT06715163")
    expect(cards).to_have_count(1)
    cards.first.locator("a").click()
    expect(modal).to_contain_text("Prépublication")
    page.go_back()
    expect(modal).to_be_hidden()
    expect(query).to_have_value("NCT06715163")
    print("Essais, statut, recherche par identifiant, retour arrière OK")

    el(".brand").click()
    expect(el("#home")).to_be_visible()
    expect(el("#topics .theme").first).to_be_visible()
    page.keyboard.press("/")
    expect(query).to_be_focused()
    page.keyboard.type("DAO")
    expect(el("#heading")).to_have_text("Recherche")
    expect(query).to_have_value("DAO")
    el('[data-type="conclusions"]').click()
    el('#results a[href="#conclusions/C-17"]').click()
    expect(modal).to_contain_text("Sources examinées")
    modal.locator("details summary").first.click()
    expect(modal.locator("details a").first).to_be_visible()
    el("dialog .close").click()
    expect(modal).to_be_hidden()
    expect(el('[data-type="conclusions"]')).to_have_attribute("aria-pressed", "true")
    expect(query).to_have_value("DAO")
    page.go_forward()
    expect(modal).to_be_visible()
    page.keyboard.press("Escape")
    expect(modal).to_be_hidden()
    expect(query).to_have_value("DAO")
    el("#clear").click()
    expect(query).to_have_value("")
    navigate("favoris")
    expect(cards).to_have_count(2)
    cards.first.locator("[data-save]").click()
    expect(cards).to_have_count(1)
    cards.first.locator("[data-save]").click()
    expect(el(".empty h2")).to_contain_text("Aucun favori")
    print("Recherche globale, conclusions et suppression des favoris OK")

    page.goto(base + "#conclusions/C-17")
    page.reload()
    expect(modal).to_be_visible()
    modal.locator("a.related").first.click()
    expect(el("article h1")).to_be_visible()
    page.go_back()
    expect(modal).to_be_visible()
    el("dialog .close").click()
    expect(modal).to_be_hidden()
    expect(el("#heading")).to_have_text("Conclusions")
    print("Lien direct vers la conclusion et navigation vers ses fiches OK")

    el(".brand").click()
    el("#highlights a").first.click()
    expect(modal).to_be_visible()
    el("dialog .close").click()
    expect(modal).to_be_hidden()
    expect(el("#home")).to_be_visible()
    query.fill("sighi")
    expect(el('#results a[href="#regimes/sighi"]')).to_be_visible()
    expect(el('#results a[href="revue/regime-sighi/"]')).to_be_visible()
    query.fill("rpah")
    el('[data-type="referentiels"]').click()
    expect(el('#results a[href="#referentiels/rpah"]')).to_be_visible()
    el('[data-type=""]').click()
    expect(el('#results a[href="#regimes/rpah"]')).to_be_visible()
    query.fill("oeufs")
    el('[data-type="aliments"]').click()
    el('#results a[href="#aliments/oeuf"]').click()
    expect(el("#food-detail")).to_contain_text("Non détectée")
    if el('[data-nav="outils"]').is_hidden():
        el(".menu").click()
    el('[data-nav="outils"]').click()
    expect(el("#outils a").first).to_be_visible()
    check_tools(page, base)
    page.goto(base + "#constructor")
    page.reload()
    expect(el("#home")).to_be_visible()
    assert not errors, errors
    print("Retour aux conclusions mises en avant et gestion des liens inconnus OK")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", nargs="?", default="docs")
    cli.add_argument("--mobile", action="store_true")
    args = cli.parse_args()
    with serve(args.site) as site, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"), headless=True)
        try:
            page = browser.new_page(viewport={"width": 390, "height": 844} if args.mobile else {"width": 1366, "height": 840})
            check(page, site)
        finally:
            browser.close()

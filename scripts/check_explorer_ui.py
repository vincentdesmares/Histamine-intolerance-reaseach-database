"""Test facultatif du dossier public sous Chromium via Playwright."""

import argparse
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
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"), headless=True)
        try:
            page = browser.new_page(viewport={"width": 390, "height": 844} if args.mobile else {"width": 1366, "height": 840})
            check(page, site)
        finally:
            browser.close()

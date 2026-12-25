"""Construit l’explorateur et ses fiches en gardant les sources à leur emplacement."""

import json
import sys
from pathlib import Path

from mkdocs.structure.files import File, Files

# MkDocs charge le hook par son chemin, sans importer le répertoire scripts.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from explorer import build_index
from parcours import build_tools

sys.path.pop(0)


def pages(nav):
    """Parcourt les sections et les liens de la navigation de mkdocs.yml."""
    if isinstance(nav, str):
        if "://" not in nav:
            yield nav
    else:
        for item in nav.values() if isinstance(nav, dict) else nav:
            yield from pages(item)


def on_config(config):
    # Le plan fourni par défaut contient des dates qui changent à chaque compilation.
    config.theme.static_templates.discard("sitemap.xml")
    return config


def on_files(files, *, config):
    public = Files(f for f in files if f.src_dir != config.docs_dir and f.src_uri != "sitemap.xml")
    root = Path(config.config_file_path).parent
    routes = {}
    home = File.generated(config, "accueil.md", content="# Atlas Histamine")
    home.dest_uri = "index.html"
    public.append(home)
    for name in [*pages(config.nav), *config.extra["downloads"]]:
        if name == home.src_uri:
            continue
        file = File(name, str(root), config.site_dir, config.use_directory_urls)
        if name == "README.md":
            file.dest_uri = "guide/index.html"
        if file.is_documentation_page():
            routes[name] = file.url
        public.append(file)
    config.extra["catalogue"] = build_index(root, routes)
    config.extra["catalogue"].update(build_tools(root, routes))
    return public


def on_page_markdown(markdown, *, page, config, **kwargs):
    if page.file.src_uri == "revue/README.md":
        return markdown.replace("](../.claude/", f"]({config.repo_url}/blob/main/.claude/")
    return markdown


def on_page_context(context, *, page, config, **kwargs):
    catalogue = config.extra["catalogue"]
    if page.file.src_uri == "accueil.md":
        # Ne jamais laisser un titre d’article fermer la balise script.
        data = json.dumps(catalogue, ensure_ascii=False, separators=(",", ":"))
        context["index_json"] = data.replace("<", r"\u003c")
    else:
        context["article"] = next(a for a in catalogue["articles"] if a["id"] == page.file.src_uri)
    return context


def on_post_build(*, config):
    (Path(config.site_dir) / ".nojekyll").write_text("", encoding="utf-8")

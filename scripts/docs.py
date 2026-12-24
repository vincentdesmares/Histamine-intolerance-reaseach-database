"""Hook MkDocs pour publier les fiches sans déplacer les originaux GitHub."""

from pathlib import Path

from mkdocs.structure.files import File, Files


def pages(nav):
    """Parcourt les sections et les liens de la navigation de mkdocs.yml."""
    if isinstance(nav, str):
        if "://" not in nav:
            yield nav
    else:
        for item in nav.values() if isinstance(nav, dict) else nav:
            yield from pages(item)


def on_files(files, *, config):
    # Garder les ressources du thème. Les annexes sont réinsérées avec leur
    # préfixe pour que tous les liens relatifs fonctionnent comme sur GitHub.
    public = Files(f for f in files if f.src_dir != config.docs_dir)
    root = Path(config.config_file_path).parent
    for name in [*pages(config.nav), *config.extra["downloads"]]:
        public.append(File(name, str(root), config.site_dir, config.use_directory_urls))
    return public


def on_page_markdown(markdown, *, page, config, **kwargs):
    # Les instructions des agents restent dans GitHub, hors de l'index de recherche.
    if page.file.src_uri == "revue/README.md":
        return markdown.replace("](../.claude/", f"]({config.repo_url}/blob/main/.claude/")
    return markdown

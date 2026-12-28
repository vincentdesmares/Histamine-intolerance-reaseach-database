.PHONY: all check test extract sync registre couverture quantifier pubmed recherche-dao veille trials trials-update urls docs-serve docs-build docs-check

PYTHON ?= python3
MKDOCS ?= mkdocs
REGISTRE = $(PYTHON) -I .claude/skills/verification-en-aveugle/scripts/registre.py
PREUVES = $(PYTHON) -I .claude/skills/niveau-de-preuve/scripts/preuves.py

# La vérification doit suivre toutes les écritures, y compris avec make -j.
all: sync
	$(MAKE) extract registre
	$(MAKE) check

check:
	$(PYTHON) scripts/check_repo.py --strict
	$(PYTHON) scripts/recherche_dao.py
	$(PYTHON) scripts/recherche_referentiels.py
	$(PYTHON) scripts/veille.py
	$(PYTHON) scripts/parcours.py
	$(PYTHON) scripts/sync_tables.py --check
	$(PYTHON) scripts/extract_sources.py --check
	$(REGISTRE) --check revue/registre.tsv
	$(PREUVES) --racine .

test:
	$(PYTHON) -m unittest discover -s tests -v

extract:
	$(PYTHON) scripts/extract_sources.py

sync:
	$(PYTHON) scripts/sync_tables.py

registre:
	$(REGISTRE) --ecrire revue/registre.tsv

couverture:
	$(REGISTRE) --check revue/registre.tsv --couverture revue/verifications.tsv

quantifier:
	$(PYTHON) scripts/quantifier.py

pubmed: extract
	$(PYTHON) scripts/pubmed.py
	$(MAKE) extract

recherche-dao:
	$(PYTHON) scripts/recherche_dao.py --compare

veille:
	@sortie=$$(mktemp -d) && \
	$(PYTHON) scripts/veille.py --collecte "$$sortie/veille.json" --rapport "$$sortie/veille.md" && \
	echo "Veille à relire dans $$sortie"

trials:
	$(PYTHON) scripts/check_trials.py

trials-update:
	$(PYTHON) scripts/check_trials.py --update
	$(MAKE) all

urls:
	$(PYTHON) scripts/check_urls.py

docs-serve:
	$(MKDOCS) serve

docs-build:
	$(MKDOCS) build --strict
	$(PYTHON) scripts/check_site.py docs

docs-check:
	$(MKDOCS) build --strict --site-dir _site
	$(PYTHON) scripts/check_site.py _site --compare docs

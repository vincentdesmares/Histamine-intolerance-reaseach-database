.PHONY: check extract sync trials urls docs-serve docs-build all

PYTHON ?= python3

all: extract sync check

check:
	$(PYTHON) scripts/check_repo.py --strict

extract:
	$(PYTHON) scripts/extract_sources.py

sync:
	$(PYTHON) scripts/sync_tables.py

trials:
	$(PYTHON) scripts/check_trials.py

trials-update:
	$(PYTHON) scripts/check_trials.py --update
	$(PYTHON) scripts/sync_tables.py

urls:
	$(PYTHON) scripts/check_urls.py

docs-serve:
	mkdocs serve

docs-build:
	mkdocs build --strict

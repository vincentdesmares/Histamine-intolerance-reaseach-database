#!/usr/bin/env python3
"""Vérificateur poli de liens externes (détection des 404/410 et redirections cassées).

Lit data/sources_extraites.csv et teste chaque URL avec limitation de débit par domaine.
Utilise uniquement la bibliothèque standard Python.

Usage :
    python3 scripts/check_urls.py
    python3 scripts/check_urls.py --limit 30 --workers 4
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent

_domain_locks: dict[str, threading.Lock] = {}
_domain_last: dict[str, float] = {}
_global_lock = threading.Lock()


def polite_wait(domain: str, min_delay: float = 0.6) -> None:
    with _global_lock:
        lock = _domain_locks.setdefault(domain, threading.Lock())
    with lock:
        now = time.monotonic()
        elapsed = now - _domain_last.get(domain, 0.0)
        if elapsed < min_delay:
            time.sleep(min_delay - elapsed)
        _domain_last[domain] = time.monotonic()


def check_one(url: str, timeout: int = 15) -> tuple[str, int | str, str]:
    domain = urlparse(url).netloc.lower()
    polite_wait(domain)
    headers = {"User-Agent": "Mozilla/5.0 (compatible; histamine-research-db-linkcheck/1.0)"}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return url, resp.status, "ok"
        except urllib.error.HTTPError as e:
            if e.code in (403, 405, 429) and method == "HEAD":
                continue
            if e.code in (403, 429):
                return url, e.code, "blocked_bot"
            return url, e.code, "error"
        except Exception as e:
            if method == "HEAD":
                continue
            return url, str(e), "error"
    return url, "unknown", "error"


def main() -> int:
    parser = argparse.ArgumentParser(description="Vérifie les URLs externes extraites.")
    parser.add_argument("--csv", type=Path, default=ROOT / "data" / "sources_extraites.csv")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int, default=0, help="Limiter le nombre d'URLs (0 = toutes)")
    parser.add_argument("--json", type=Path, help="Sauvegarde les résultats en JSON")
    args = parser.parse_args()

    if not args.csv.exists():
        print("Lancez d'abord `python3 scripts/extract_sources.py`.", file=sys.stderr)
        return 1

    with args.csv.open(encoding="utf-8", newline="") as f:
        urls = [r["url"] for r in csv.DictReader(f) if r.get("url")]

    if args.limit > 0:
        urls = urls[: args.limit]

    print(f"Vérification de {len(urls)} URLs externes ({args.workers} threads)...")
    broken, blocked, ok = [], [], []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(check_one, u) for u in urls]
        for fut in as_completed(futs):
            url, status, state = fut.result()
            if state == "ok":
                ok.append((url, status))
            elif state == "blocked_bot":
                blocked.append((url, status))
            else:
                broken.append((url, status))
                print(f"  [BROKEN] {status} -> {url}")

    print(f"\nRésultat : {len(ok)} OK | {len(blocked)} protégées anti-bot (403/429) | {len(broken)} en erreur")
    if args.json:
        args.json.write_text(
            json.dumps({"ok": ok, "blocked": blocked, "broken": broken}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())

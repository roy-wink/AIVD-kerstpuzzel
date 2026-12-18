"""Gerichte nlwiki-opvragingen met een hervatbare lokale cache."""
import gzip
import json
import re
import time
from collections import defaultdict
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

MAP = Path(__file__).resolve().parent
DUMP = MAP.parent / "woordenvinder" / "nlwiki-latest-all-titles-in-ns0.gz"
CACHE = MAP / "categorieen.json"
API = "https://nl.wikipedia.org/w/api.php?"
AGENT = "Kerstpuzzel22/1.0 (https://github.com/roy-wink/AIVD-kerstpuzzel)"


def titels(termen, pad=DUMP):
    """Bewaar alleen exacte schrijfwijzen en varianten met een kwalificatie."""
    resultaat = defaultdict(set)
    with gzip.open(pad, "rt", encoding="utf-8-sig") as bron:
        for regel in bron:
            titel = regel.strip().replace("_", " ")
            if not titel or titel == "page title":
                continue
            basis = re.sub(r"\s*\([^()]*\)$", "", titel).upper()
            if basis in termen:
                resultaat[basis].add(titel)
    return resultaat


def verzoek(params):
    req = Request(API + urlencode(params), headers={"User-Agent": AGENT})
    for poging in range(4):
        time.sleep(1)
        try:
            with urlopen(req, timeout=40) as response:
                data = json.load(response)
            if "error" not in data:
                return data
            if data["error"]["code"] not in ("maxlag", "ratelimited"):
                raise RuntimeError(data["error"])
            fout = RuntimeError(data["error"])
        except HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504):
                raise
            fout = exc
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            fout = exc
        if poging == 3:
            raise fout
        advies = getattr(fout, "headers", {}).get("Retry-After", "0")
        time.sleep(max(5 * 2**poging, int(advies) if advies.isdigit() else 0))


def batch(namen):
    params = dict(action="query", format="json", formatversion=2, redirects=1,
                  prop="categories|pageprops", ppprop="disambiguation",
                  clshow="!hidden", cllimit="max", maxlag=5, titles="|".join(namen))
    links, paginas, overslaan = {}, defaultdict(set), set()
    while True:
        data = verzoek(params)
        query = data.get("query", {})
        for soort in ("normalized", "redirects"):
            for link in query.get(soort, []):
                links[link["from"]] = link["to"]
        for p in query.get("pages", []):
            naam = p["title"]
            cats = {c["title"] for c in p.get("categories", [])}
            paginas[naam].update(c for c in cats if not c.startswith("Categorie:Wikipedia:"))
            if ("disambiguation" in p.get("pageprops", {}) or p.get("missing")
                    or p.get("invalid") or "Categorie:Wikipedia:Doorverwijspagina" in cats):
                overslaan.add(naam)
        if "continue" not in data:
            break
        params.update(data["continue"])

    resultaat = {}
    for bron in namen:
        doel, gezien = bron, set()
        while doel in links and doel not in gezien:
            gezien.add(doel)
            doel = links[doel]
        if doel not in paginas and doel not in gezien:
            raise RuntimeError(f"Onvolledig API-antwoord voor {bron}")
        resultaat[bron] = [] if doel in overslaan else sorted(paginas[doel])
    return resultaat


def aanvullen(namen, cache, pad=CACHE):
    nieuw = sorted(set(namen).difference(cache))
    for i in range(0, len(nieuw), 50):
        groep = nieuw[i:i+50]
        cache.update(batch(groep))
        tmp = pad.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
        tmp.replace(pad)
        print(f"Wikipedia: {i + len(groep)}/{len(nieuw)}", flush=True)

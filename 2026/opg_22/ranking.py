"""Rangschik bestaande drietallen. Start dit bestand in Spyder of via de CLI."""
import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

from categories import CACHE, DUMP, MAP, aanvullen, titels

<<<<<<< Updated upstream
ANTWOORD = "AAAAABCCCEEEEHHIIIIIKKLMNOOORRRSSSSSTTYY"  # Voorbeeld uit de opgave, in de volgorde van het bestand
=======
ANTWOORD = "AAAACEEIKLLMNOOSTU" 
>>>>>>> Stashed changes
ONLINE = False
DIEPTE = 1  # 0 = directe categorieën, 1 of 2 = ook bovenliggende categorieën


def kenmerken(index, cache, diepte):
    # Per term en kenmerk de kortste route vanaf een concrete artikeltitel.
    resultaat = defaultdict(dict)
    for term, namen in index.items():
        routes = resultaat[term]
        for naam in sorted(namen):
            match = re.search(r" \(([^()]+)\)$", naam)
            label = match[1] if match else ""
            if not match and "-" in naam:
                label = naam.rsplit("-", 1)[1]
            if len(label) >= 3 and label.isalpha():
                routes.setdefault("Titelhint: " + label.casefold(), (0, naam))
            for cat in cache.get(naam, []):
                routes.setdefault(cat, (0, naam))
        for niveau in range(1, diepte + 1):
            for cat, (afstand, bron) in sorted(routes.items()):
                if afstand == niveau - 1 and cat.startswith("Categorie:"):
                    for ouder in cache.get(cat, []):
                        routes.setdefault(ouder, (niveau, bron + " → " + cat))
    return resultaat


def beoordeel(rij, kenmerken_per_term):
    gedeeld = defaultdict(list)
    for term in rij:
        for kenmerk, (afstand, bron) in kenmerken_per_term.get(term, {}).items():
            gedeeld[kenmerk].append((afstand, bron))
    beste = (0, "", "")
    for kenmerk, routes in gedeeld.items():
        if len(routes) < 2:
            continue
        diepte = max(d for d, _ in routes)
        if kenmerk.startswith("Titelhint:"):
            punten = 60
        else:
            punten = (100, 75, 50)[diepte]
        if len(routes) == 2:
            punten //= 5
        bewijs = " | ".join(bron for _, bron in routes)
        beste = max(beste, (punten, kenmerk, bewijs))
    return beste


def rangschik(pad, online=False, diepte=1, dump=DUMP, cachepad=CACHE):
    pad = Path(pad)
    rijen = []
    for regel in pad.read_text(encoding="utf-8-sig").splitlines():
        if regel.strip():
            rij = tuple(w.strip().upper() for w in regel.split(","))
            if len(rij) != 3 or not all(rij):
                raise ValueError(f"Geen drietal: {regel}")
            rijen.append(rij)
    termen = {w for rij in rijen for w in rij}
    index = titels(termen, dump)
    cache = json.loads(cachepad.read_text(encoding="utf-8")) if cachepad.exists() else {}
    laag = {naam for namen in index.values() for naam in namen}
    print(f"{len(rijen)} drietallen, {len(index)}/{len(termen)} termen met titel")
    for niveau in range(diepte + 1):
        print(f"Niveau {niveau}: {len(laag - cache.keys())} nog niet in cache")
        if online:
            try:
                aanvullen(laag, cache, cachepad)
            except (OSError, RuntimeError) as exc:
                print(f"Onvolledige ranking wegens fout: {exc}. "
                      "Start opnieuw met --online om verder te gaan.")
                break
        laag = {cat for naam in laag for cat in cache.get(naam, [])}
    kenmerken_per_term = kenmerken(index, cache, diepte)
    scores = []
    for rij in rijen:
        score, kenmerk, bewijs = beoordeel(rij, kenmerken_per_term)
        scores.append((score, *rij, kenmerk, bewijs))
    scores.sort(key=lambda r: (-r[0], r[1:4]))
    uitvoer = pad.with_name(pad.stem + "_ranking.csv")
    with uitvoer.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["Score", "Term 1", "Term 2", "Term 3", "Verband", "Bronnen"])
        for rij in scores:
            # Laat Excel namen met een formuleprefix als tekst behandelen.
            writer.writerow(["'" + x if isinstance(x, str) and x.startswith(("=", "+", "-", "@"))
                             else x for x in rij])
    print(f"{sum(r[0] >= 50 for r in scores)} met een gedeeld kenmerk voor alle drie")
    print(uitvoer)
    return scores


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bestand", nargs="?", type=Path,
                        default=MAP / f"{ANTWOORD}_combinaties.txt")
    parser.add_argument("--online", action="store_true", default=ONLINE)
    parser.add_argument("--diepte", type=int, choices=[0, 1, 2], default=DIEPTE)
    args = parser.parse_args()
    rangschik(args.bestand, args.online, args.diepte)

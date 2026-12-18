import gzip
import re
from pathlib import Path

MAP = Path(__file__).resolve().parent

woorden = set()

with gzip.open(MAP / "nlwiki-latest-all-titles-in-ns0.gz",
               "rt", encoding="utf-8") as bestand:

    next(bestand)  # Header overslaan

    for regel in bestand:
        woord = regel.strip().upper()

        # Underscores vervangen door spaties
        woord = woord.replace("_", " ")

        # Toevoegingen tussen haakjes aan het einde verwijderen
        woord = re.sub(r"\s*\([^()]*\)$", "", woord)

        # Woorden met cijfers overslaan
        if any(c.isdigit() for c in woord):
            continue

        # Alleen letters, spaties en koppeltekens
        if not woord.replace(" ", "").replace("-", "").isalpha():
            continue

        woorden.add(woord)

with open(MAP / "wiki.txt", "w", encoding="utf-8") as bestand:
    for woord in sorted(woorden):
        print(woord, file=bestand)

print(f"{len(woorden):,} unieke termen")
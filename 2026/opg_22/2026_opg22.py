from collections import Counter, defaultdict
from pathlib import Path
from string import ascii_uppercase
from time import perf_counter


# ================= INSTELLINGEN =================

ANTWOORD = "AAAAABCCCEEEEHHIIIIIKKLMNOOORRRSSSSSTTYY"

USE_WORDLIST = True
USE_WIKI = True
USE_WIKI_LOS = True
USE_FOOD = False

RANKING = False  # Optioneel, zie ranking.py voor ONLINE en DIEPTE

# ================================================

MAP = Path(__file__).resolve().parent


def normaliseer(woord):
    return woord.strip().upper().replace("-", "").replace(" ", "")


def maak_wiki_los():
    """Genereer een lijst met unieke losse woorden uit Wikipedia-titels."""

    print("Bezig met genereren van wiki_los.txt...")

    woorden = set()

    with (MAP / "wiki.txt").open(encoding="utf-8-sig") as bestand:
        for regel in bestand:
            regel = regel.strip().upper()

            # Splits op spaties en koppeltekens
            for woord in regel.replace("-", " ").split():
                if woord.isalpha():
                    woorden.add(woord)

    with (MAP / "wiki_los.txt").open("w", encoding="utf-8") as bestand:
        for woord in sorted(woorden):
            print(woord, file=bestand)

    print(f"{len(woorden):,} unieke losse Wikipedia-woorden")


def zoek(antwoord):
    """Zoek alle mogelijke deelanagrammen."""

    antwoord = antwoord.strip().upper()

    # Selecteer woordenlijsten
    bestanden = []

    if USE_FOOD:
        bestanden.append("food.txt")

    if USE_WORDLIST:
        bestanden.append("wordlist.txt")

    if USE_WIKI:
        bestanden.append("wiki.txt")

    if USE_WIKI_LOS:

        if not (MAP / "wiki_los.txt").exists():
            maak_wiki_los()

        bestanden.append("wiki_los.txt")

    if not bestanden:
        raise ValueError("Selecteer minimaal één woordenlijst.")

    # Voeg iedere ontbrekende letter drie keer toe
    voorraad = {
        letter: Counter(antwoord + 3 * letter)
        for letter in ascii_uppercase
        if letter not in antwoord
    }

    groepen = {letter: set() for letter in voorraad}

    # Lees de geselecteerde woordenlijsten
    for bestand in bestanden:

        print(f"\nBezig met {bestand}...")

        aantal_voor = sum(len(w) for w in groepen.values())

        with (MAP / bestand).open(encoding="utf-8-sig") as bron:
            for regel in bron:

                woord = regel.strip().upper()
                letters = normaliseer(woord)

                # Controleer de beginletter
                if not letters or letters[0] not in voorraad:
                    continue

                begin = letters[0]

                # Beginletter mag maar één keer voorkomen
                if begin in letters[1:]:
                    continue

                # Controleer de maximale lengte
                if len(letters) > len(antwoord) + 1:
                    continue

                # Controleer of alle benodigde letters beschikbaar zijn
                if not (Counter(letters) - voorraad[begin]):
                    groepen[begin].add(woord)

        aantal_na = sum(len(w) for w in groepen.values())

        print(f"Nieuwe kandidaten: {aantal_na - aantal_voor:,}")
        print(f"Totaal kandidaten: {aantal_na:,}")

    # Schrijf alle deelanagrammen naar één bestand
    pad = MAP / f"{antwoord}.txt"

    with pad.open("w", encoding="utf-8") as uitvoer:

        for begin, woorden in groepen.items():

            print(f"[{begin}] ({len(woorden)})", file=uitvoer)

            for woord in sorted(woorden):
                print(woord, file=uitvoer)

            print(file=uitvoer)

    print("\nDeelanagrammen per beginletter:")

    for begin, woorden in groepen.items():
        print(f"  {begin}: {len(woorden):,}")

    print(f"\nTotaal: {sum(len(w) for w in groepen.values()):,} woorden")

    return groepen


def zoek_combinaties(antwoord, groepen):
    """Zoek alle unieke drietallen die exact het antwoord vormen."""

    resultaten = set()
    N = len(antwoord)

    # Reserveer voldoende bits per letter
    bits = (N + 1).bit_length() + 1

    def encode(woord):
        return sum(
            1 << (bits * (ord(c) - ord("A")))
            for c in woord
        )

    doel = encode(antwoord)

    # Hoogste bit per letter voor controle op negatieve aantallen
    masker = sum(
        1 << (bits * i + bits - 1)
        for i in range(26)
    )

    for begin, woorden in groepen.items():

        # Minimaal drie kandidaten nodig
        if len(woorden) < 3:
            continue

        start_letter = perf_counter()
        aantal_voor = len(resultaten)

        print(f"\nBezig met {begin} ({len(woorden):,} woorden)")

        # Groepeer op lengte en letterverdeling
        lengtes = defaultdict(dict)
        anagrammen = defaultdict(list)

        for woord in woorden:

            # Verwijder de gemeenschappelijke beginletter
            rest = normaliseer(woord)[1:]
            code = encode(rest)

            lengtes[len(rest)][code] = None
            anagrammen[code].append(woord)

        # Minimale lengte van het langste woord
        minimum = (N + 2) // 3

        # Eerste woord, het langste van de drie
        for a in range(N, minimum - 1, -1):

            if a not in lengtes:
                continue

            # Mogelijke lengtes van het tweede woord
            b_min = (N - a + 1) // 2
            b_max = min(a, N - a)

            for b in range(b_max, b_min - 1, -1):

                # Lengte van het derde woord
                c = N - a - b

                if b not in lengtes or c not in lengtes:
                    continue

                for code1 in lengtes[a]:

                    restant = doel - code1

                    for code2 in lengtes[b]:

                        # Voorkom dubbele combinaties
                        if a == b and code2 < code1:
                            continue

                        code3 = restant - code2

                        # Zijn er letters te vaak gebruikt?
                        if code3 & masker:
                            continue

                        # Voorkom dubbele combinaties
                        if b == c and code3 < code2:
                            continue

                        # Bestaat het derde woord?
                        if code3 not in anagrammen:
                            continue

                        # Doorloop alle passende anagrammen
                        for w1 in anagrammen[code1]:
                            for w2 in anagrammen[code2]:
                                for w3 in anagrammen[code3]:

                                    # Alleen drie verschillende termen
                                    if len({w1, w2, w3}) == 3:

                                        resultaten.add(
                                            tuple(sorted((w1, w2, w3)))
                                        )

        tijd_letter = perf_counter() - start_letter

        print(f"  Gevonden: {len(resultaten) - aantal_voor:,}")
        print(f"  Tussenstand: {len(resultaten):,}")
        print(f"  Rekentijd: {tijd_letter:.2f} seconden")

    # Schrijf alle gevonden combinaties weg
    pad = MAP / f"{antwoord}_combinaties.txt"

    with pad.open("w", encoding="utf-8") as uitvoer:

        for combinatie in sorted(resultaten):
            print(", ".join(combinatie), file=uitvoer)

    print(f"\nTotaal: {len(resultaten):,} combinaties")

    return resultaten


if __name__ == "__main__":

    start = perf_counter()

    ANTWOORD = ANTWOORD.strip().upper()

    if not ANTWOORD or not set(ANTWOORD) <= set(ascii_uppercase):
        raise ValueError("Het antwoord mag alleen letters A-Z bevatten.")

    print(f"Antwoord: {ANTWOORD}")
    print(f"Aantal letters: {len(ANTWOORD)}")

    groepen = zoek(ANTWOORD)

    tussen = perf_counter()

    print(f"\nZoektijd deelanagrammen: {tussen - start:.2f} seconden")

    resultaten = zoek_combinaties(ANTWOORD, groepen)

    einde = perf_counter()

    print(f"\nZoektijd combinaties: {einde - tussen:.2f} seconden")
    print(f"Totale rekentijd: {einde - start:.2f} seconden")

    if RANKING:
        from ranking import DIEPTE, ONLINE, rangschik

        rangschik(MAP / f"{ANTWOORD}_combinaties.txt", ONLINE, DIEPTE)

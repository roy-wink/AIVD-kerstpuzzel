# Opgave 22 – combinaties rangschikken

Gebruik Python 3.9 of nieuwer. De scripts gebruiken alleen de standaardbibliotheek.
De bestaande solver werkt standaard zoals voorheen.

## In Spyder

1. Open `ranking.py`. Laat `ANTWOORD` voor de eerste test op het voorbeeld staan.
2. Voer het bestand uit. Het leest de bestaande lijst met combinaties en schrijft
   een afzonderlijke `*_combinaties_ranking.csv` (UTF-8 met puntkomma's).
3. Zet `ONLINE = True` voor Wikipedia-categorieën. Begin met `DIEPTE = 0`.
   Kies daarna eventueel 1 of 2 voor bovenliggende categorieën.
4. Vul voor een andere lijst het deel van de bestandsnaam vóór
   `_combinaties.txt` in bij `ANTWOORD`. De volgorde moet exact overeenkomen.

Wil je direct na het zoeken rangschikken, zet dan `RANKING = True` in
`2026_opg22.py`. De solver gebruikt dan zijn eigen antwoord en de instellingen
`ONLINE` en `DIEPTE` uit `ranking.py`.

## Terminal vanuit deze map

```sh
python ranking.py
python ranking.py AAAEEEGJLLLOOPT_combinaties.txt --online --diepte 0
python -m unittest -v test_ranking
```

## Wat betekent de score?

De titelindex leest de bestaande gzip in `../woordenvinder` regel voor regel.
Alleen titels die na het verwijderen van een toevoeging tussen haakjes en
omzetting naar hoofdletters bij een term passen, blijven in het geheugen.
Een los woord uit een titel krijgt de categorieën van die titel dus niet zomaar mee.

Voor ieder drietal telt alleen het sterkste verband. De CSV geeft de gebruikte
titels en eventuele tussenliggende categorieën. Alle rijen blijven behouden.

| Gedeeld kenmerk | Drie termen | Twee termen |
| --- | ---: | ---: |
| Directe categorie | 100 | 20 |
| Hoogstens één stap omhoog | 75 | 15 |
| Zelfde titeltoevoeging of laatste deel na koppelteken | 60 | 12 |
| Hoogstens twee stappen omhoog | 50 | 10 |
| Geen overeenkomst gevonden | 0 | 0 |

De titelregel gebruikt één alfabetisch woord van minstens drie letters.
Dit is een heuristiek, bedacht met het gegeven stedenvoorbeeld in gedachten.
Verschillende betekenissen, verwijzingen naar hetzelfde artikel en algemene
categorieën kunnen toevallige treffers opleveren. Controleer de kolom Bronnen.
Een nul kan ook betekenen dat een titel of categorie ontbreekt.

## Netwerk en opslag

Offline gebruikt het script titelkenmerken en eerder gecachte categorieën.
Online stuurt het de gevonden artikeltitels en eventueel categorienamen in groepen
van maximaal 50 naar nl.wikipedia.org. De oorspronkelijke combinaties blijven lokaal.
De eerste ronde kan minuten duren. De cache `categorieen.json` wordt na elke
volledige groep bewaard. Na onderbreking kun je dezelfde opdracht herhalen.
Verwijder de cache voor een volledige verversing. Gebruik één proces tegelijk
per cachebestand. De cache en rankings worden door Git genegeerd.

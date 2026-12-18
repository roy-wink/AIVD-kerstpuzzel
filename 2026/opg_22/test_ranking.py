import gzip
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from categories import aanvullen, batch
from ranking import beoordeel, kenmerken, rangschik


class RankingTest(unittest.TestCase):
    def test_voorbeeld_en_behoud(self):
        with TemporaryDirectory() as tmp:
            pad = Path(tmp)
            dump = pad / "test.gz"
            with gzip.open(dump, "wt", encoding="utf-8") as f:
                f.write("page_title\nMadrid\nMadrid_(stad)\nMilaan_(stad)\nMonaco-Stad\n")
            bron = pad / "test.txt"
            bron.write_text("A, B, C\nMADRID, MILAAN, MONACO-STAD\n", encoding="utf-8")
            with patch("categories.verzoek", side_effect=AssertionError):
                scores = rangschik(bron, dump=dump, cachepad=pad / "test.json")
            self.assertEqual([r[0] for r in scores], [60, 0])
            self.assertEqual(scores[0][4], "Titelhint: stad")

    def test_bovenliggende_categorie_en_cyclus(self):
        index = {x: {x} for x in "ABC"}
        cache = {"A": ["Categorie:X"], "B": ["Categorie:X"], "C": ["Categorie:Y"],
                 "Categorie:Y": ["Categorie:X"], "Categorie:X": ["Categorie:Y"]}
        for niveau, score in enumerate([20, 75, 75]):
            self.assertEqual(beoordeel("ABC", kenmerken(index, cache, niveau))[0], score)

    def test_vervolg_en_redirect(self):
        antwoorden = [
            {"query": {"redirects": [{"from": "a", "to": "A"}],
                       "pages": [{"title": "A", "categories": [{"title": "Categorie:X"}]},
                                 {"title": "B", "pageprops": {"disambiguation": ""}}]},
             "continue": {"clcontinue": "abc", "continue": "||"}},
            {"query": {"pages": [{"title": "A", "categories": [{"title": "Categorie:Y"}]},
                                 {"title": "B", "categories": [{"title": "Categorie:Z"}]}]}}
        ]
        with patch("categories.verzoek", side_effect=antwoorden):
            self.assertEqual(batch(["a", "B"]), {"a": ["Categorie:X", "Categorie:Y"], "B": []})

    def test_hervatten(self):
        with TemporaryDirectory() as tmp:
            pad = Path(tmp) / "cache.json"
            namen = {str(i) for i in range(51)}
            with patch("categories.batch", side_effect=lambda groep: dict.fromkeys(groep, [])) as api:
                aanvullen(namen, {}, pad)
                aanvullen(namen, json.loads(pad.read_text()), pad)
                self.assertEqual(api.call_count, 2)


if __name__ == "__main__":
    unittest.main()

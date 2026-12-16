from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from demo.build_sqlite import build
from demo_catalog import SQLiteCatalog


class DemoCatalogTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "catalog.sqlite"
        build(self.path)
        self.catalog = SQLiteCatalog(self.path)

    def test_reference_data(self):
        self.assertEqual(self.catalog.get_year_range(), (2002, 2007))
        self.assertEqual(self.catalog.get_all_ratings(), ["PG", "R"])
        self.assertEqual(len(self.catalog.get_all_categories()), 2)

    def test_keyword_and_pagination(self):
        self.assertEqual(self.catalog.count_by_keyword("Trail"), 3)
        self.assertEqual([r["film_id"] for r in self.catalog.search_by_keyword("Trail", 2)], [1, 2])
        self.assertEqual([r["film_id"] for r in self.catalog.search_by_keyword("Trail", 2, 2)], [3])
        self.assertEqual(self.catalog.search_by_keyword("no matches"), [])

    def test_genre_and_years(self):
        self.assertEqual(self.catalog.count_by_genre_and_years(1, 2004, 2006), 2)
        self.assertEqual([r["film_id"] for r in self.catalog.search_by_genre_and_years(1, 2004, 2006)], [2, 1])

    def test_rating(self):
        self.assertEqual(self.catalog.count_by_rating("PG"), 3)
        self.assertEqual([r["film_id"] for r in self.catalog.search_by_rating("PG")], [1, 2, 4])

    def test_fixture_refuses_overwrite(self):
        with self.assertRaises(FileExistsError):
            build(self.path)
        self.assertEqual(self.catalog.count_by_keyword("Trail"), 3)

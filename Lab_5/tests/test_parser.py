import os
import unittest
from unittest.mock import patch, MagicMock

from src.parser import ForumParser
from src.database import DatabaseRepository


FIXTURE_PATH = os.path.join(
    os.path.dirname(__file__), "fixtures", "sample_forum.html"
)


class TestForumParser(unittest.TestCase):
    """Тесты парсера"""

    def setUp(self):
        with open(FIXTURE_PATH, "r", encoding="utf-8") as f:
            self.html = f.read()
        self.parser = ForumParser()

    # корректное извлечение данных
    def test_parse_html_extracts_valid_posts(self):
        posts = self.parser.parse_html(self.html)
        self.assertEqual(len(posts), 3)  # 4-й пост без ID отброшен

        ids = {p["id"] for p in posts}
        self.assertEqual(ids, {101, 102, 103})

        first = next(p for p in posts if p["id"] == 101)
        self.assertEqual(first["name"], "alice")
        self.assertIn("<b>первый</b>", first["message"])

    # сохранение в БД
    def test_save_to_db(self):
        posts = self.parser.parse_html(self.html)
        repo = DatabaseRepository(":memory:")
        try:
            saved = self.parser.save_to_db(posts, repo)
            self.assertEqual(saved, 3)
            self.assertEqual(len(repo.get_by_name("alice")), 2)
            self.assertEqual(len(repo.get_by_name("bob")), 1)
        finally:
            repo.close()

    # parse_page с моком requests
    @patch("src.parser.requests.Session.get")
    def test_parse_page_uses_headers_and_parses(self, mock_get):
        mock_response = MagicMock()
        mock_response.text = self.html
        mock_response.apparent_encoding = "utf-8"
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        posts = self.parser.parse_page("https://example.com/forum")
        self.assertEqual(len(posts), 3)
        mock_get.assert_called_once()


if __name__ == "__main__":
    unittest.main()
import os
import unittest
from src.database import DatabaseRepository
from src.parser import ForumParser

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


def load_fixture(filename: str) -> str:
    """Читает HTML-фикстуру из каталога fixtures."""
    with open(os.path.join(FIXTURES_DIR, filename), encoding="utf-8") as f:
        return f.read()


class TestForumParser(unittest.TestCase):
    """Юнит-тесты класса ForumParser (без обращения к сети)."""

    def setUp(self):
        self.parser = ForumParser()
        self.html = load_fixture("forum_page.html")

    # --- parse_html ---

    def test_parse_html_extracts_all_comments(self):
        """Из фикстуры извлекаются все три комментария."""
        comments = self.parser.parse_html(self.html)
        self.assertEqual(len(comments), 3)

    def test_parse_html_extracts_fields_correctly(self):
        """Поля id, name и message извлекаются корректно."""
        comments = self.parser.parse_html(self.html)
        self.assertEqual(comments[0]["id"], 1)
        self.assertEqual(comments[0]["name"], "ivanov")
        self.assertEqual(comments[1]["id"], 2)
        self.assertEqual(comments[1]["name"], "petrov")
        self.assertEqual(comments[2]["id"], 3)
        self.assertEqual(comments[2]["name"], "ivanov")

    def test_parse_html_preserves_inner_markup(self):
        """Текст сообщения сохраняет внутреннюю HTML-разметку."""
        comments = self.parser.parse_html(self.html)
        self.assertIn("<b>статья</b>", comments[0]["message"])
        self.assertIn('<a href="/svaga">', comments[2]["message"])

    def test_parse_html_empty_page_returns_empty_list(self):
        """Пустая страница даёт пустой список комментариев."""
        self.assertEqual(self.parser.parse_html("<html><body></body></html>"), [])

    def test_parse_html_skips_incomplete_comments(self):
        """Комментарии без id или без автора пропускаются."""
        html = (
            # есть id и message, но нет автора
            "<div class='card card_answer' data-id='10'>"
            "  <div class='card__comment'>Без автора</div>"
            "</div>"
            # есть автор и message, но нет data-id
            "<div class='card card_answer'>"
            "  <span class='user__name'>Без id</span>"
            "  <div class='card__comment'>Текст</div>"
            "</div>"
            # есть id и автор, но нет message
            "<div class='card card_answer' data-id='11'>"
            "  <span class='user__name'>Без текста</span>"
            "</div>"
        )
        self.assertEqual(self.parser.parse_html(html), [])

    def test_parse_html_skips_non_integer_id(self):
        """data-id, который не парсится в int, приводит к пропуску."""
        html = (
            "<div class='card card_answer' data-id='abc'>"
            "  <span class='user__name'>ivanov</span>"
            "  <div class='card__comment'>Текст</div>"
            "</div>"
        )
        self.assertEqual(self.parser.parse_html(html), [])

    # --- save_to_db ---

    def test_save_to_db_stores_all_records(self):
        """save_to_db сохраняет все комментарии и возвращает их количество."""
        repository = DatabaseRepository(":memory:")
        comments = self.parser.parse_html(self.html)
        saved = self.parser.save_to_db(comments, repository)
        self.assertEqual(saved, 3)
        self.assertEqual(repository.get_by_id(1)["name"], "ivanov")
        self.assertEqual(repository.get_by_id(2)["name"], "petrov")
        repository.close()

    def test_save_to_db_empty_list_returns_zero(self):
        """Пустой список не сохраняет записей."""
        repository = DatabaseRepository(":memory:")
        self.assertEqual(self.parser.save_to_db([], repository), 0)
        repository.close()

    def test_save_to_db_is_idempotent(self):
        """Повторный вызов не падает на PRIMARY KEY и не создаёт дублей."""
        repository = DatabaseRepository(":memory:")
        comments = self.parser.parse_html(self.html)

        first = self.parser.save_to_db(comments, repository)
        second = self.parser.save_to_db(comments, repository)

        self.assertEqual(first, 3)
        self.assertEqual(second, 0)
        # ivanov встречается в двух комментариях (id=1 и id=3)
        self.assertEqual(len(repository.get_by_name("ivanov")), 2)
        self.assertEqual(len(repository.get_by_name("petrov")), 1)
        repository.close()

    def test_save_to_db_partial_overlap(self):
        """Если часть записей уже есть, досохраняются только новые."""
        repository = DatabaseRepository(":memory:")
        comments = self.parser.parse_html(self.html)

        # сохраняем первые два комментария
        self.parser.save_to_db(comments[:2], repository)
        # теперь сохраняем все три — должен добавиться только третий
        saved = self.parser.save_to_db(comments, repository)

        self.assertEqual(saved, 1)
        self.assertIsNotNone(repository.get_by_id(3))
        repository.close()

    def test_parse_html_converts_br_to_newline(self):
        """Тег <br> заменяется на перенос строки в message."""
        html = (
            "<div class='card card_answer' data-id='1'>"
            "  <span class='user__name'>ivanov</span>"
            "  <div class='card__comment'>"
            "    Первая строка<br>Вторая строка"
            "  </div>"
            "</div>"
        )
        comments = self.parser.parse_html(html)
        self.assertEqual(len(comments), 1)
        self.assertIn("\n", comments[0]["message"])
        self.assertNotIn("<br", comments[0]["message"])
    



if __name__ == "__main__":
    unittest.main()
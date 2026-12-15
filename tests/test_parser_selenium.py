import os
import unittest
from unittest.mock import MagicMock, patch
from src.parser import ForumParser

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


def load_fixture(filename: str) -> str:
    """Читает HTML-фикстуру из каталога fixtures."""
    with open(os.path.join(FIXTURES_DIR, filename), encoding="utf-8") as f:
        return f.read()


class TestForumParserSelenium(unittest.TestCase):
    """Тесты Selenium-обвязки через моки (без реального браузера)."""

    def setUp(self):
        self.parser = ForumParser()
        self.html = load_fixture("forum_page.html")

    def test_parse_page_selenium_collects_comments_once(self):
        """parse_page_selenium корректно собирает комментарии из page_source."""
        fake_driver = MagicMock()
        fake_driver.page_source = self.html

        with patch.object(self.parser, "_create_driver", return_value=fake_driver), \
             patch.object(self.parser, "_wait_for_element"), \
             patch("src.parser.time.sleep"):
            comments = self.parser.parse_page_selenium(
                "http://example.invalid",
                max_scrolls=1,
                no_new_limit=1,
            )

        self.assertEqual(len(comments), 3)
        self.assertEqual(comments[0]["id"], 1)
        fake_driver.quit.assert_called_once()
        fake_driver.get.assert_called_once_with("http://example.invalid")

    def test_parse_page_selenium_closes_driver_on_error(self):
        """При ошибке внутри try/finally driver.quit всё равно вызывается."""
        fake_driver = MagicMock()
        fake_driver.page_source = ""
        fake_driver.get.side_effect = RuntimeError("boom")

        with patch.object(self.parser, "_create_driver", return_value=fake_driver), \
             patch.object(self.parser, "_wait_for_element"), \
             patch("src.parser.time.sleep"):
            comments = self.parser.parse_page_selenium(
                "http://example.invalid", max_scrolls=1, no_new_limit=1
            )

        self.assertEqual(comments, [])
        fake_driver.quit.assert_called_once()

    def test_wait_for_element_skipped_when_selector_empty(self):
        """Если wait_selector пуст, ожидание не выполняется."""
        parser = ForumParser(wait_selector="")
        driver = MagicMock()
        parser._wait_for_element(driver)  # не должно бросить исключение

    def test_create_driver_applies_options(self):
        """_create_driver передаёт нужные опции Chrome и таймаут загрузки."""
        with patch("selenium.webdriver.Chrome") as chrome_cls:
            chrome_cls.return_value = MagicMock()
            driver = self.parser._create_driver(headless=True)

        chrome_cls.assert_called_once()
        driver.set_page_load_timeout.assert_called_once_with(30)

    def test_wait_for_element_calls_webdriverwait(self):
        """_wait_for_element создаёт WebDriverWait с нужным таймаутом."""
        driver = MagicMock()

        with patch("selenium.webdriver.support.ui.WebDriverWait") as wait_cls:
            wait_cls.return_value.until.return_value = True
            self.parser._wait_for_element(driver)

        wait_cls.assert_called_once()
        args, kwargs = wait_cls.call_args
        self.assertIs(args[0], driver)
        self.assertEqual(args[1], self.parser._wait_timeout)


if __name__ == "__main__":
    unittest.main()
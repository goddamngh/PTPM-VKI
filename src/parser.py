"""Модуль веб-парсера: извлечение комментариев с форумных страниц."""

import requests
from bs4 import BeautifulSoup

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
}


class ForumParser:
    """Парсер комментариев с форумных страниц."""

    def __init__(
        self,
        headers=None,
        comment_selector="div.comment",
        author_selector=".author",
        message_selector=".message",
    ):
        self._headers = headers if headers is not None else DEFAULT_HEADERS
        self._comment_selector = comment_selector
        self._author_selector = author_selector
        self._message_selector = message_selector

    def parse_page(self, url: str):
        """Скачивает страницу по URL и возвращает список распарсенных комментариев."""
        response = requests.get(url, headers=self._headers, timeout=10)
        response.raise_for_status()
        return self.parse_html(response.text)

    def parse_html(self, html: str):
        """Разбирает HTML-код страницы и возвращает список комментариев.

        Каждый комментарий представлен словарём с ключами id, name и message.
        """
        soup = BeautifulSoup(html, "lxml")
        comments = []
        for element in soup.select(self._comment_selector):
            comment_id = self._extract_id(element)
            author = self._extract_text(element, self._author_selector)
            message = self._extract_html(element, self._message_selector)
            if comment_id is None or author is None or message is None:
                continue
            comments.append(
                {"id": comment_id, "name": author, "message": message}
            )
        return comments

    @staticmethod
    def _extract_id(element):
        """Извлекает числовой идентификатор из атрибутов data-id или id."""
        for attribute in ("data-id", "id"):
            value = element.get(attribute)
            if value is None:
                continue
            try:
                return int(value)
            except (TypeError, ValueError):
                continue
        return None

    def _extract_text(self, element, selector):
        """Возвращает очищенный текст первого подходящего элемента или None."""
        node = element.select_one(selector)
        if node is None:
            return None
        return node.get_text(strip=True)

    def _extract_html(self, element, selector):
        """Возвращает внутреннюю HTML-разметку элемента или None."""
        node = element.select_one(selector)
        if node is None:
            return None
        return node.decode_contents().strip()

    def save_to_db(self, parsed_data, repository):
        """Сохраняет распарсенные комментарии в репозиторий. Возвращает число записей."""
        saved = 0
        for item in parsed_data:
            repository.add(
                comment_id=item["id"],
                username=item["name"],
                message=item["message"],
            )
            saved += 1
        return saved

"""Модуль веб-парсера: извлечение комментариев с форумных страниц через Selenium."""

import time

from bs4 import BeautifulSoup


class ForumParser:
    """Парсер комментариев с форумных страниц (динамическая загрузка)."""

    def __init__(
        self,
        comment_selector="div.card.card_answer",
        author_selector=".user__name",
        message_selector=".card__comment",
        wait_selector="div.card.card_answer",
        wait_timeout=15,
        user_agent=(
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        accept_language="ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    ):
        self._comment_selector = comment_selector
        self._author_selector = author_selector
        self._message_selector = message_selector
        self._wait_selector = wait_selector
        self._wait_timeout = wait_timeout
        self._user_agent = user_agent
        self._accept_language = accept_language

    # ------------------------------------------------------------------
    # Загрузка страницы через Selenium
    # ------------------------------------------------------------------

    def parse_page_selenium(
        self,
        url: str,
        headless: bool = True,
        max_scrolls: int = 30,
        scroll_step: int = 500,
        scroll_pause: float = 1.0,
        initial_wait: float = 2.0,
        no_new_limit: int = 8,
    ):
        """Загружает страницу и собирает комментарии по мере скролла.

        Виртуализированный список: при прокрутке старые карточки исчезают
        из DOM, поэтому парсим на каждой итерации и объединяем по id.
        """
        driver = self._create_driver(headless=headless)
        collected: dict[int, dict] = {}

        try:
            print(f"[selenium] открываю {url}", flush=True)
            try:
                driver.get(url)
            except Exception as exc:
                print(f"[warn] driver.get: {exc}; продолжаем", flush=True)

            print("[selenium] жду появления комментариев...", flush=True)
            self._wait_for_element(driver)
            time.sleep(initial_wait)

            no_new = 0
            while(no_new <= no_new_limit):
                html = driver.page_source
                fresh = self.parse_html(html)
                added = 0
                for c in fresh:
                    if c["id"] not in collected:
                        collected[c["id"]] = c
                        added += 1

                if added == 0:
                    no_new += 1
                    if no_new >= no_new_limit:
                        print(
                            f"[selenium] {no_new_limit} итераций без новых — стоп",
                            flush=True,
                        )
                        break
                else:
                    no_new = 0

                driver.execute_script(f"window.scrollBy(0, {scroll_step});")
                time.sleep(scroll_pause)
        finally:
            driver.quit()

        return sorted(collected.values(), key=lambda c: c["id"])

    # ------------------------------------------------------------------
    # Selenium-обвязка
    # ------------------------------------------------------------------

    def _create_driver(self, headless: bool):
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options as ChromeOptions
        except ImportError as exc:
            raise RuntimeError(
                "Selenium не установлен. Выполните: pip install selenium"
            ) from exc

        options = ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        options.add_argument(f"--user-agent={self._user_agent}")
        options.add_argument(f"--lang={self._accept_language}")
        options.page_load_strategy = "eager"

        driver = webdriver.Chrome(options=options)
        driver.set_page_load_timeout(30)
        return driver

    def _wait_for_element(self, driver):
        """Ждёт появления элемента с комментариями."""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC

        if not self._wait_selector:
            return
        WebDriverWait(driver, self._wait_timeout).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, self._wait_selector)
            )
        )

    # ------------------------------------------------------------------
    # Парсинг HTML
    # ------------------------------------------------------------------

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
        """Извлекает числовой идентификатор из атрибута data-id карточки."""
        value = element.get("data-id")
        if value is None:
            return None
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    def _extract_text(self, element, selector):
        """Возвращает очищенный текст первого подходящего элемента или None."""
        node = element.select_one(selector)
        if node is None:
            return None
        return node.get_text(strip=True)

    def _extract_html(self, element, selector):
        """Возвращает HTML-содержимое элемента, заменив <br> на переносы строки."""
        node = element.select_one(selector)
        if node is None:
            return None
        for br in node.find_all("br"):
            br.replace_with("\n")
        return node.decode_contents().strip()

    # ------------------------------------------------------------------
    # Сохранение в БД
    # ------------------------------------------------------------------

    def save_to_db(self, parsed_data, repository):
        """Сохраняет распарсенные комментарии в репозиторий.

        Уже существующие записи (по id) пропускаются, чтобы повторный запуск
        не падал на ограничении PRIMARY KEY.
        Возвращает число реально добавленных записей.
        """
        saved = 0
        for item in parsed_data:
            if repository.get_by_id(item["id"]) is not None:
                continue
            repository.add(
                comment_id=item["id"],
                username=item["name"],
                message=item["message"],
            )
            saved += 1
        return saved
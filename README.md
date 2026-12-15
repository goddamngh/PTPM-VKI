# PTPM-VKI
# 📂 Лабораторная работа №5

## 📝 Тема: Автоматизированный сбор данных (парсинг) и тестирование на Python

---

## 🎯 Цель работы
Изучить основы веб-парсинга, автоматического тестирования и работы с сетевыми запросами в экосистеме Python. Получить практические навыки работы с библиотеками `requests` и `BeautifulSoup4` для проведения автоматизированного тестирования.

---

## 🛠 Технологический стек
* **Язык программирования:** Python 3.X
* **Работа с сетью:** `requests`
* **Парсинг HTML:** `beautifulsoup4` + `lxml`
* **Хранение данных:** встроенная `sqlite3`
* **Тестирование:** `unittest` (встроенная библиотека)

---

## 📁 Структура проекта
```text
Lab_5/
├── src/
│   ├── __init__.py
│   ├── database.py       # Модуль 1: класс DatabaseRepository (работа с SQLite)
│   └── parser.py         # Модуль 2: класс ForumParser (веб-парсер)
├── tests/
│   ├── __init__.py
│   ├── test_database.py  # Тесты репозитория БД
│   ├── test_parser.py    # Тесты парсера
│   └── fixtures/
│       └── forum_page.html  # HTML-слепок страницы для тестов парсера
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🔧 Модуль 1: `DatabaseRepository` (`src/database.py`)
Класс-репозиторий для хранения комментариев форума в базе SQLite. Принимает в конструкторе путь к файлу БД или строку `:memory:` для тестов.

Таблица `comments`:
| Поле | Тип / ограничение | Описание |
|------|-------------------|----------|
| `id` | `INTEGER PRIMARY KEY` | Уникальный идентификатор сообщения |
| `name` | `TEXT NOT NULL` (≤ 256) | Логин пользователя |
| `message` | `TEXT NOT NULL` (≤ 8096) | Текст сообщения с HTML-разметкой |

Методы:
* `get_by_id(comment_id)` — запись по id или `None`.
* `get_by_name(username)` — список записей пользователя.
* `add(comment_id, username, message)` — добавление с валидацией типов и длины строк; возвращает `True`.
* `update(comment_id, new_message)` — изменение `message` с валидацией длины.
* `delete(comment_id)` — удаление записи.

---

## 🌐 Модуль 2: `ForumParser` (`src/parser.py`)
Парсер комментариев с форумных страниц.

* `parse_page(url)` — скачивает HTML через `requests` (с заголовками, включая `User-Agent`) и разбирает его.
* `parse_html(html)` — разбирает HTML через `BeautifulSoup`, возвращает список комментариев `{id, name, message}` с сохранением внутренней HTML-разметки.
* `save_to_db(parsed_data, repository)` — сохраняет распарсенные комментарии через `DatabaseRepository`.

Селекторы по умолчанию: контейнер `div.comment`, автор `.author`, текст `.message`; идентификатор извлекается из атрибута `data-id` (или `id`).

---

## ▶️ Настройка и запуск

### 1. Создание виртуального окружения
```bash
python -m venv venv
source venv/bin/activate.fish
```

### 2. Установка зависимостей
```bash
pip3 install -r requirements.txt
```

### 3. Запуск тестов
```bash
python -m unittest discover -s tests -v
```

### 4. coverage
```bash
sudo pacman -S python-coverage
coverage --version
coverage run --source=src -m unittest discover
coverage report -m
coverage html
```


---

## 📚 Полезные ссылки
* 📘 [Документация Requests](https://requests.readthedocs.io/) — отправка HTTP-запросов, настройка заголовков.
* 📘 [Beautiful Soup 4 (en)](https://beautiful-soup-4.readthedocs.io/en/latest/) — поиск элементов, работа с CSS-селекторами.
* 📘 [Python unittest (Official)](https://docs.python.org/3/library/unittest.html) — руководство по юнит-тестам.

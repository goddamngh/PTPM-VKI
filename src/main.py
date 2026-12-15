"""Точка входа: запуск парсера, сохранение в БД и вывод комментариев."""

from parser import ForumParser
from database import DatabaseRepository

DB_PATH = "comments.db"


def print_comments(comments):
    """Печатает список комментариев в читаемом виде."""
    if not comments:
        print("Комментарии не найдены.")
        return
    for comment in comments:
        print(f"автор: {comment['name']}")
        print(f"айди: {comment['id']}")
        print(f"текст комментария: {comment['message']}")
        print("-" * 40)


def main():
    url = "https://www.woman.ru/relations/family/thread-svekrov-udarila-muzh-ne-vstal-na-zaschitu-id6498949/"

    parser = ForumParser()
    comments = parser.parse_page_selenium(url, headless=False)
    print(f"[parser] получено комментариев: {len(comments)}", flush=True)

    repository = DatabaseRepository(DB_PATH)
    try:
        saved = parser.save_to_db(comments, repository)
        print(f"[db] сохранено новых записей: {saved}", flush=True)

        # Читаем обратно из БД, чтобы убедиться, что данные сохранены
        db_comments = []
        for c in comments:
            row = repository.get_by_id(c["id"])
            if row is not None:
                db_comments.append(row)
    finally:
        repository.close()

    print(f"URL: {url}")
    print(f"Найдено комментариев: {len(db_comments)}\n")
    print_comments(db_comments)


if __name__ == "__main__":
    main()
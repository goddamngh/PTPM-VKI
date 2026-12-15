"""Точка входа: запуск парсера и вывод комментариев в консоль."""

import sys

from parser import ForumParser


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
    args = sys.argv[1:]
    use_requests = "--requests" in args
    args = [a for a in args if not a.startswith("--")]

    url = args[0] if args else "https://www.woman.ru/relations/family/thread-svekrov-udarila-muzh-ne-vstal-na-zaschitu-id6498949/"

    parser = ForumParser()
    if use_requests:
        comments = parser.parse_page(url)
    else:
        comments = parser.parse_page_selenium(url, headless=False)

    print(f"URL: {url}")
    print(f"Найдено комментариев: {len(comments)}\n")
    print_comments(comments)


if __name__ == "__main__":
    main()
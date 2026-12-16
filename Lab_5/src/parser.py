import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any

from src.database import DatabaseRepository


class ForumParser:

    DEFAULT_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    }

    def __init__(
        self,
        post_selector: str = ".post",
        id_attr: str = "data-post-id",
        author_selector: str = ".author",
        message_selector: str = ".message",
        timeout: int = 10,
    ):
        """
        :param post_selector: CSS-селектор контейнера одного поста.
        :param id_attr: HTML-атрибут, в котором хранится ID поста.
        :param author_selector: CSS-селектор элемента с логином автора.
        :param message_selector: CSS-селектор элемента с текстом сообщения.
        :param timeout: таймаут HTTP-запроса в секундах.
        """
        self.post_selector = post_selector
        self.id_attr = id_attr
        self.author_selector = author_selector
        self.message_selector = message_selector
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(self.DEFAULT_HEADERS)

    # Загрузка страницы
    def fetch_html(self, url: str) -> str:
        """Получить HTML-код страницы по URL."""
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        response.encoding = response.apparent_encoding
        return response.text

    # Разбор HTML
    def parse_html(self, html: str) -> List[Dict[str, Any]]:

        soup = BeautifulSoup(html, "lxml")
        posts: List[Dict[str, Any]] = []

        for post in soup.select(self.post_selector):
            # ID
            post_id_raw = post.get(self.id_attr)
            if post_id_raw is None:
                continue
            try:
                post_id = int(post_id_raw)
            except (TypeError, ValueError):
                continue

            # Автор
            author_tag = post.select_one(self.author_selector)
            if not author_tag:
                continue
            author = author_tag.get_text(strip=True)
            if not author:
                continue

            # Сообщение
            message_tag = post.select_one(self.message_selector)
            if not message_tag:
                continue
            message = "".join(str(child) for child in message_tag.children).strip()
            if not message:
                continue

            posts.append({
                "id": post_id,
                "name": author,
                "message": message,
            })

        return posts

    def parse_page(self, url: str) -> List[Dict[str, Any]]:
        """Загрузить страницу и распарсить её."""
        html = self.fetch_html(url)
        return self.parse_html(html)

    # ---------- Сохранение в БД ----------
    def save_to_db(
        self,
        parsed_data: List[Dict[str, Any]],
        repository: DatabaseRepository,
    ) -> int:
        """
        Сохранить распарсенные данные в БД через репозиторий
        """
        saved_count = 0
        for item in parsed_data:
            try:
                repository.add(
                    comment_id=item["id"],
                    username=item["name"],
                    message=item["message"],
                )
                saved_count += 1
            except (ValueError, TypeError):
                continue
        return saved_count
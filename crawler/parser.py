from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from bs4 import BeautifulSoup

from utils.slugify import slugify


BlockType = Literal["paragraph", "image"]


@dataclass(slots=True)
class ArticleBlock:
    type: BlockType
    content: str
    alt: str = ""


@dataclass(slots=True)
class Article:
    title: str
    source: str
    publish_time: str
    url: str
    slug: str
    blocks: list[ArticleBlock] = field(default_factory=list)


class WeChatArticleParser:
    def parse(self, url: str, html: str) -> Article:
        soup = BeautifulSoup(html, "lxml")

        title = self._extract_text(
            soup.select_one("#activity-name")
            or soup.select_one("h1")
            or soup.title
        ) or "untitled-article"

        source = self._extract_text(
            soup.select_one("#js_name")
            or soup.select_one(".profile_nickname")
        ) or "Unknown Source"

        publish_time = self._extract_text(
            soup.select_one("#publish_time")
            or soup.select_one("em.rich_media_meta.rich_media_meta_text")
        ) or ""

        container = (
            soup.select_one("#js_content")
            or soup.select_one(".rich_media_content")
            or soup.body
        )
        blocks = self._extract_blocks(container)

        return Article(
            title=title,
            source=source,
            publish_time=publish_time,
            url=url,
            slug=slugify(title),
            blocks=blocks,
        )

    def _extract_blocks(self, container) -> list[ArticleBlock]:
        if container is None:
            return []

        blocks: list[ArticleBlock] = []
        seen_text: set[str] = set()
        seen_images: set[str] = set()

        for node in container.find_all(["p", "section", "blockquote", "img"], recursive=True):
            if node.name == "img":
                image_url = self._pick_image_url(node)
                if image_url and image_url not in seen_images:
                    seen_images.add(image_url)
                    blocks.append(
                        ArticleBlock(
                            type="image",
                            content=image_url,
                            alt=(node.get("alt") or "").strip(),
                        )
                    )
                continue

            text = node.get_text(" ", strip=True)
            if text and text not in seen_text:
                seen_text.add(text)
                blocks.append(ArticleBlock(type="paragraph", content=text))

            for image in node.find_all("img"):
                image_url = self._pick_image_url(image)
                if image_url and image_url not in seen_images:
                    seen_images.add(image_url)
                    blocks.append(
                        ArticleBlock(
                            type="image",
                            content=image_url,
                            alt=(image.get("alt") or "").strip(),
                        )
                    )

        return blocks

    @staticmethod
    def _pick_image_url(node) -> str:
        candidates = [
            node.get("data-src"),
            node.get("src"),
            node.get("data-backsrc"),
        ]
        for candidate in candidates:
            if candidate and candidate.startswith("http"):
                return candidate.strip()
        return ""

    @staticmethod
    def _extract_text(node) -> str:
        if node is None:
            return ""
        return node.get_text(strip=True)

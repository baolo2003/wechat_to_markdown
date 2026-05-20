from __future__ import annotations

from pathlib import Path
from urllib.parse import urlparse

import requests

from config import Settings
from crawler.parser import Article, ArticleBlock


class ImageDownloader:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.images_dir = settings.output_dir / "images"

    def download(self, article: Article) -> Article:
        updated_blocks: list[ArticleBlock] = []
        image_index = 1

        for block in article.blocks:
            if block.type != "image":
                updated_blocks.append(block)
                continue

            local_path = self._download_image(article.slug, image_index, block.content)
            image_index += 1
            updated_blocks.append(
                ArticleBlock(
                    type="image",
                    content=local_path.as_posix(),
                    alt=block.alt,
                )
            )

        article.blocks = updated_blocks
        return article

    def _download_image(self, slug: str, index: int, url: str) -> Path:
        headers = {
            "User-Agent": self.settings.user_agent,
            "Referer": "https://mp.weixin.qq.com/",
        }
        if self.settings.cookie:
            headers["Cookie"] = self.settings.cookie

        response = requests.get(url, headers=headers, timeout=self.settings.timeout_seconds)
        response.raise_for_status()

        suffix = self._guess_suffix(url, response.headers.get("Content-Type", ""))
        filename = f"{slug}_{index:02d}{suffix}"
        local_path = self.images_dir / filename
        local_path.write_bytes(response.content)
        return Path("images") / filename

    @staticmethod
    def _guess_suffix(url: str, content_type: str) -> str:
        path = urlparse(url).path.lower()
        for ext in (".jpg", ".jpeg", ".png", ".gif", ".webp"):
            if path.endswith(ext):
                return ext
        if "png" in content_type:
            return ".png"
        if "gif" in content_type:
            return ".gif"
        if "webp" in content_type:
            return ".webp"
        return ".jpg"

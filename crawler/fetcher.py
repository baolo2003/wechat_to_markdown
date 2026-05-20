from __future__ import annotations

import requests

from config import Settings


class ArticleFetcher:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def fetch(self, url: str) -> str:
        headers = {
            "User-Agent": self.settings.user_agent,
            "Referer": "https://mp.weixin.qq.com/",
        }
        if self.settings.cookie:
            headers["Cookie"] = self.settings.cookie

        response = requests.get(url, headers=headers, timeout=self.settings.timeout_seconds)
        response.raise_for_status()
        return self._decode_response(response)

    @staticmethod
    def _decode_response(response: requests.Response) -> str:
        # WeChat article pages are normally UTF-8. apparent_encoding can guess
        # incorrectly and turn Chinese text into mojibake.
        try:
            return response.content.decode("utf-8")
        except UnicodeDecodeError:
            encoding = response.encoding or response.apparent_encoding or "utf-8"
            return response.content.decode(encoding, errors="replace")

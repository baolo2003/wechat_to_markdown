from __future__ import annotations

import re


def slugify(value: str) -> str:
    text = value.strip().lower()
    text = re.sub(r"\s+", "-", text)
    text = re.sub(r"[^\w\-\u4e00-\u9fff]", "", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text or "article"

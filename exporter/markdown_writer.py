from __future__ import annotations

from pathlib import Path

from crawler.parser import Article


class MarkdownWriter:
    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir

    def write(self, article: Article) -> Path:
        path = self.output_dir / f"{article.slug}.md"
        path.write_text(self._render(article), encoding="utf-8")
        return path

    def _render(self, article: Article) -> str:
        lines = [f"# {article.title}", ""]
        lines.append(f"- 来源：{article.source}")
        if article.publish_time:
            lines.append(f"- 时间：{article.publish_time}")
        lines.append(f"- 原文：{article.url}")
        lines.append("")

        for block in article.blocks:
            if block.type == "paragraph":
                lines.append(block.content)
                lines.append("")
            elif block.type == "image":
                alt = block.alt or article.title
                lines.append(f"![{alt}]({block.content})")
                lines.append("")

        return "\n".join(lines).strip() + "\n"

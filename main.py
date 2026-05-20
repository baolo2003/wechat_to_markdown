from __future__ import annotations

import argparse
from pathlib import Path

from config import load_settings
from crawler.fetcher import ArticleFetcher
from crawler.image_downloader import ImageDownloader
from crawler.parser import WeChatArticleParser
from exporter.markdown_writer import MarkdownWriter


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fetch WeChat articles and export them as Markdown files."
    )
    parser.add_argument(
        "--url",
        action="append",
        default=[],
        help="A WeChat article URL. Repeat this argument for multiple URLs.",
    )
    parser.add_argument(
        "--url-file",
        type=Path,
        help="Path to a text file that contains one URL per line.",
    )
    return parser


def load_urls(args: argparse.Namespace) -> list[str]:
    urls = list(args.url)
    if args.url_file:
        file_urls = [
            line.strip()
            for line in args.url_file.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        urls.extend(file_urls)
    return list(dict.fromkeys(urls))


def main() -> None:
    args = build_parser().parse_args()
    urls = load_urls(args)
    if not urls:
        raise SystemExit("No article URL provided. Use --url or --url-file.")

    settings = load_settings()
    fetcher = ArticleFetcher(settings)
    parser = WeChatArticleParser()
    image_downloader = ImageDownloader(settings)
    writer = MarkdownWriter(settings.output_dir)

    for url in urls:
        print(f"Processing: {url}")
        html = fetcher.fetch(url)
        article = parser.parse(url, html)
        article = image_downloader.download(article)
        output_path = writer.write(article)
        print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()

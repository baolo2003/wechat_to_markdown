from __future__ import annotations

import argparse
from pathlib import Path

from config import load_settings
from feishu.sync import FeishuMarkdownSync


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Create Feishu documents from generated Markdown files."
    )
    parser.add_argument(
        "markdown",
        nargs="*",
        type=Path,
        help="Markdown file paths. If omitted, all .md files under output/ are synced.",
    )
    parser.add_argument(
        "--title",
        help="Custom title. Only valid when syncing one Markdown file.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    settings = load_settings()
    markdown_files = args.markdown or sorted(settings.output_dir.glob("*.md"))

    if not markdown_files:
        raise SystemExit("No Markdown files found.")
    if args.title and len(markdown_files) > 1:
        raise SystemExit("--title can only be used with one Markdown file.")

    syncer = FeishuMarkdownSync(settings)
    for markdown_path in markdown_files:
        print(f"Syncing: {markdown_path}")
        document_id = syncer.sync_file(markdown_path, args.title)
        print(f"Created Feishu document: https://feishu.cn/docx/{document_id}")


if __name__ == "__main__":
    main()

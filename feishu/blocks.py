from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


TEXT_BLOCK = 2
HEADING_BLOCKS = {
    1: 3,
    2: 4,
    3: 5,
    4: 6,
    5: 7,
    6: 8,
}
BULLET_BLOCK = 12
ORDERED_BLOCK = 13
QUOTE_BLOCK = 15
IMAGE_BLOCK = 27
TEXT_FIELD_BY_BLOCK_TYPE = {
    TEXT_BLOCK: "text",
    3: "heading1",
    4: "heading2",
    5: "heading3",
    6: "heading4",
    7: "heading5",
    8: "heading6",
    BULLET_BLOCK: "bullet",
    ORDERED_BLOCK: "ordered",
    QUOTE_BLOCK: "quote",
}


@dataclass(slots=True)
class PendingImage:
    block_index: int
    image_path: Path


@dataclass(slots=True)
class BlockBuildResult:
    blocks: list[dict]
    images: list[PendingImage]


class MarkdownBlockBuilder:
    def __init__(self, markdown_path: Path) -> None:
        self.markdown_path = markdown_path
        self.base_dir = markdown_path.parent

    def build(self) -> BlockBuildResult:
        blocks: list[dict] = []
        images: list[PendingImage] = []

        for raw_line in self.markdown_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line:
                continue

            image_match = re.fullmatch(r"!\[(.*?)\]\((.*?)\)", line)
            if image_match:
                image_path = self._resolve_image_path(image_match.group(2))
                block_index = len(blocks)
                blocks.append({"block_type": IMAGE_BLOCK, "image": {}})
                images.append(PendingImage(block_index=block_index, image_path=image_path))
                continue

            heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)
            if heading_match:
                level = len(heading_match.group(1))
                blocks.append(self._text_block(HEADING_BLOCKS[level], heading_match.group(2)))
                continue

            if line.startswith("> "):
                blocks.append(self._text_block(QUOTE_BLOCK, line[2:].strip()))
                continue

            ordered_match = re.match(r"^\d+\.\s+(.+)$", line)
            if ordered_match:
                blocks.append(self._text_block(ORDERED_BLOCK, ordered_match.group(1)))
                continue

            if line.startswith("- "):
                blocks.append(self._text_block(BULLET_BLOCK, line[2:].strip()))
                continue

            blocks.append(self._text_block(TEXT_BLOCK, line))

        return BlockBuildResult(blocks=blocks, images=images)

    def _resolve_image_path(self, value: str) -> Path:
        path = Path(value)
        if not path.is_absolute():
            path = self.base_dir / path
        return path

    @staticmethod
    def _text_block(block_type: int, content: str) -> dict:
        field_name = TEXT_FIELD_BY_BLOCK_TYPE[block_type]
        return {
            "block_type": block_type,
            field_name: {
                "elements": [
                    {
                        "text_run": {
                            "content": content,
                            "text_element_style": {},
                        }
                    }
                ],
                "style": {},
            },
        }

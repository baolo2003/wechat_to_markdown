from __future__ import annotations

from pathlib import Path

from config import Settings
from feishu.blocks import MarkdownBlockBuilder
from feishu.client import FeishuClient


class FeishuMarkdownSync:
    def __init__(self, settings: Settings) -> None:
        self.client = FeishuClient(settings)

    def sync_file(self, markdown_path: Path, title: str | None = None) -> str:
        markdown_path = markdown_path.resolve()
        document_title = title or markdown_path.stem
        document_id = self.client.create_document(document_title)

        build_result = MarkdownBlockBuilder(markdown_path).build()
        image_paths = {
            pending_image.block_index: pending_image.image_path
            for pending_image in build_result.images
        }

        for index, block in enumerate(build_result.blocks):
            created_blocks = self.client.create_blocks(document_id, [block], index=index)
            if index not in image_paths:
                continue

            block_id = self._extract_created_block_id(created_blocks)
            file_token = self.client.upload_image(block_id, image_paths[index])
            self.client.update_image(document_id, block_id, file_token)

        return document_id

    @staticmethod
    def _extract_created_block_id(created_blocks: list[dict]) -> str:
        if not created_blocks:
            raise RuntimeError("Feishu did not return the created image block id.")

        block_id = created_blocks[0].get("block_id")
        if not block_id:
            raise RuntimeError(f"Feishu returned image block without block_id: {created_blocks[0]}")
        return block_id

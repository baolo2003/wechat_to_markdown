from __future__ import annotations

import mimetypes
import time
from pathlib import Path
from typing import Any

import requests

from config import Settings


class FeishuApiError(RuntimeError):
    pass


class FeishuClient:
    BASE_URL = "https://open.feishu.cn/open-apis"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._tenant_access_token: str | None = None

    def create_document(self, title: str) -> str:
        body: dict[str, Any] = {"title": title}
        if self.settings.feishu_folder_token:
            body["folder_token"] = self.settings.feishu_folder_token

        data = self._request("POST", "/docx/v1/documents", json=body)
        document = data.get("document") or {}
        document_id = document.get("document_id") or data.get("document_id")
        if not document_id:
            raise FeishuApiError(f"Feishu did not return document_id: {data}")
        return document_id

    def create_blocks(
        self, document_id: str, blocks: list[dict], index: int = 0
    ) -> list[dict]:
        if not blocks:
            return []

        created_blocks: list[dict] = []
        for offset in range(0, len(blocks), 50):
            chunk = blocks[offset : offset + 50]
            data = self._request(
                "POST",
                f"/docx/v1/documents/{document_id}/blocks/{document_id}/children",
                json={"children": chunk, "index": index + offset},
            )
            created_blocks.extend(data.get("children") or [])
            time.sleep(0.35)
        return created_blocks

    def update_image(self, document_id: str, block_id: str, file_token: str) -> None:
        self._request(
            "PATCH",
            f"/docx/v1/documents/{document_id}/blocks/{block_id}",
            json={"replace_image": {"token": file_token}},
        )

    def upload_image(self, image_block_id: str, image_path: Path) -> str:
        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        content_type = mimetypes.guess_type(image_path.name)[0] or "image/jpeg"
        with image_path.open("rb") as image_file:
            files = {
                "file": (image_path.name, image_file, content_type),
            }
            data = {
                "file_name": image_path.name,
                "parent_type": "docx_image",
                "parent_node": image_block_id,
                "size": str(image_path.stat().st_size),
            }
            response = requests.post(
                f"{self.BASE_URL}/drive/v1/medias/upload_all",
                headers={"Authorization": f"Bearer {self.tenant_access_token}"},
                data=data,
                files=files,
                timeout=60,
            )

        payload = response.json()
        if response.status_code >= 400 or payload.get("code") != 0:
            raise FeishuApiError(f"Feishu image upload failed: {payload}")

        file_token = (payload.get("data") or {}).get("file_token")
        if not file_token:
            raise FeishuApiError(f"Feishu did not return file_token: {payload}")
        return file_token

    @property
    def tenant_access_token(self) -> str:
        if not self._tenant_access_token:
            self._tenant_access_token = self._get_tenant_access_token()
        return self._tenant_access_token

    def _get_tenant_access_token(self) -> str:
        if not self.settings.feishu_app_id or not self.settings.feishu_app_secret:
            raise FeishuApiError(
                "Missing FEISHU_APP_ID or FEISHU_APP_SECRET. Please configure them in .env."
            )

        response = requests.post(
            f"{self.BASE_URL}/auth/v3/tenant_access_token/internal",
            json={
                "app_id": self.settings.feishu_app_id,
                "app_secret": self.settings.feishu_app_secret,
            },
            timeout=20,
        )
        payload = response.json()
        if response.status_code >= 400 or payload.get("code") != 0:
            raise FeishuApiError(f"Feishu auth failed: {payload}")

        token = payload.get("tenant_access_token")
        if not token:
            raise FeishuApiError(f"Feishu did not return tenant_access_token: {payload}")
        return token

    def _request(self, method: str, path: str, **kwargs: Any) -> dict:
        headers = kwargs.pop("headers", {})
        headers.update(
            {
                "Authorization": f"Bearer {self.tenant_access_token}",
                "Content-Type": "application/json; charset=utf-8",
            }
        )

        response = requests.request(
            method,
            f"{self.BASE_URL}{path}",
            headers=headers,
            timeout=30,
            **kwargs,
        )
        payload = response.json()
        if response.status_code >= 400 or payload.get("code") != 0:
            raise FeishuApiError(f"Feishu request failed {method} {path}: {payload}")
        return payload.get("data") or {}

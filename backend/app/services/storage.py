"""Private original-document storage adapters.

Local storage is intended for development and single-node deployments. S3-compatible storage
is available through the optional boto3 dependency. Objects are addressed by opaque UUID keys;
user-supplied filenames are metadata only and never become filesystem paths.
"""
from __future__ import annotations

from pathlib import Path
from typing import Protocol
from uuid import UUID

from app.core.config import get_settings


class DocumentStorage(Protocol):
    """Minimal interface for storing and deleting original document bytes."""

    def put(self, tenant_id: UUID, document_id: UUID, content: bytes) -> str:
        """Persist content and return an opaque storage key."""

    def delete(self, storage_key: str) -> None:
        """Delete a previously stored object."""


class LocalDocumentStorage:
    """Store private document objects under a configured local directory."""

    def __init__(self, root: str) -> None:
        self.root = Path(root).expanduser().resolve()

    def put(self, tenant_id: UUID, document_id: UUID, content: bytes) -> str:
        key = f"{tenant_id}/{document_id}"
        destination = (self.root / key).resolve()
        if self.root not in destination.parents:
            raise ValueError("Invalid storage key")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)
        return key

    def delete(self, storage_key: str) -> None:
        destination = (self.root / storage_key).resolve()
        if self.root not in destination.parents:
            raise ValueError("Invalid storage key")
        destination.unlink(missing_ok=True)


class S3DocumentStorage:
    """Store private document objects in an S3-compatible bucket."""

    def __init__(self, bucket: str, endpoint_url: str | None = None) -> None:
        try:
            import boto3
        except ImportError as error:
            raise RuntimeError("Install the backend s3 extra to use S3 storage") from error
        self.bucket = bucket
        self.client = boto3.client("s3", endpoint_url=endpoint_url)

    def put(self, tenant_id: UUID, document_id: UUID, content: bytes) -> str:
        key = f"{tenant_id}/{document_id}"
        self.client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=content,
            ServerSideEncryption="AES256",
        )
        return key

    def delete(self, storage_key: str) -> None:
        self.client.delete_object(Bucket=self.bucket, Key=storage_key)


def get_document_storage() -> DocumentStorage:
    """Build the configured storage adapter lazily."""
    settings = get_settings()
    if settings.storage_provider == "s3":
        if not settings.s3_bucket:
            raise RuntimeError("S3_BUCKET is required when STORAGE_PROVIDER=s3")
        return S3DocumentStorage(settings.s3_bucket, settings.s3_endpoint_url)
    return LocalDocumentStorage(settings.storage_local_path)

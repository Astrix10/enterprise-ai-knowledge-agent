"""Unit tests for private original-document storage."""
from uuid import uuid4

import pytest

from app.services.storage import LocalDocumentStorage


def test_local_storage_round_trip(tmp_path):
    """Objects are stored by opaque tenant/document identifiers and can be removed."""
    tenant_id, document_id = uuid4(), uuid4()
    storage = LocalDocumentStorage(str(tmp_path))
    key = storage.put(tenant_id, document_id, b"private document bytes")

    assert key == f"{tenant_id}/{document_id}"
    assert (tmp_path / key).read_bytes() == b"private document bytes"

    storage.delete(key)
    assert not (tmp_path / key).exists()


def test_local_storage_rejects_path_traversal(tmp_path):
    """A caller cannot escape the configured private storage root."""
    storage = LocalDocumentStorage(str(tmp_path))
    with pytest.raises(ValueError, match="Invalid storage key"):
        storage.delete("../../outside")

"""Checksum errors must not overwrite previously downloaded inputs."""

import hashlib

import pytest

from benchmarks.download_data import fetch_artifact


def test_existing_pinned_file_is_verified_offline(tmp_path):
    content = b"pinned experiment input\n"
    path = tmp_path / "reference.txt"
    path.write_bytes(content)
    item = {
        "path": path.name,
        "sha256": hashlib.sha256(content).hexdigest(),
        "url": "https://example.invalid/not-needed",
    }
    assert fetch_artifact(item, tmp_path) == path
    assert path.read_bytes() == content


def test_corrupt_cached_file_is_rejected_without_overwriting(tmp_path):
    path = tmp_path / "reference.txt"
    path.write_bytes(b"corrupt")
    item = {
        "path": path.name,
        "sha256": hashlib.sha256(b"original").hexdigest(),
        "url": "https://example.invalid/not-needed",
    }
    with pytest.raises(ValueError, match="Checksum mismatch"):
        fetch_artifact(item, tmp_path)
    assert path.read_bytes() == b"corrupt"

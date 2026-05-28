import pytest
from app.ingest.auth import ConfigAPIKeyStore


def test_resolves_known_key_to_project():
    store = ConfigAPIKeyStore("k1:projA,k2:projB")
    assert store.resolve("k1") == "projA"
    assert store.resolve("k2") == "projB"


def test_unknown_key_returns_none():
    store = ConfigAPIKeyStore("k1:projA")
    assert store.resolve("nope") is None


def test_ignores_malformed_pairs():
    store = ConfigAPIKeyStore("k1:projA,garbage,:emptykey,k2:")
    assert store.resolve("k1") == "projA"
    assert store.resolve("garbage") is None

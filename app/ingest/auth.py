import secrets
from typing import Optional, Protocol

from fastapi import Header, HTTPException

from app.config import settings


class APIKeyStore(Protocol):
    def resolve(self, key: str) -> Optional[str]: ...


class ConfigAPIKeyStore:
    """Seeds keys from a 'key:project,key:project' config string.

    Swappable for a Postgres-backed store in a later slice (same protocol).
    """

    def __init__(self, raw: str):
        self._map: dict[str, str] = {}
        for pair in raw.split(","):
            if pair.count(":") != 1:
                continue
            key, project = pair.split(":")
            if key and project:
                self._map[key] = project

    def resolve(self, key: str) -> Optional[str]:
        for known, project in self._map.items():
            if secrets.compare_digest(known, key):
                return project
        return None


_store: APIKeyStore = ConfigAPIKeyStore(settings.api_keys)


def get_store() -> APIKeyStore:
    return _store


async def require_project(x_api_key: str = Header(default="")) -> str:
    project = get_store().resolve(x_api_key)
    if project is None:
        raise HTTPException(status_code=401, detail="invalid api key")
    return project

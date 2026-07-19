#!/usr/bin/env python3
"""Load registry/users.yaml without external deps."""

from __future__ import annotations

from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
USERS = ROOT / "registry" / "users.yaml"


def _parse_simple_users_yaml(text: str) -> list[dict[str, Any]]:
    """Minimal YAML subset for registry/users.yaml (no PyYAML required)."""
    users: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    in_channels = False

    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.strip().startswith("#"):
            continue
        if line.startswith("users:"):
            continue
        if line.startswith("  - "):
            if current:
                users.append(current)
            current = {}
            in_channels = False
            rest = line[4:].strip()
            if rest and ":" in rest:
                k, v = rest.split(":", 1)
                current[k.strip()] = _scalar(v.strip())
            continue
        if current is None:
            continue
        if line.startswith("    channels:"):
            current["channels"] = {}
            in_channels = True
            continue
        if in_channels and line.startswith("      "):
            k, _, v = line.strip().partition(":")
            current.setdefault("channels", {})[k.strip()] = _scalar(v.strip())
            continue
        in_channels = False
        if line.startswith("    ") and ":" in line:
            k, _, v = line.strip().partition(":")
            key = k.strip()
            val = v.strip()
            if key == "roles":
                inner = val.strip("[]")
                current[key] = [x.strip() for x in inner.split(",") if x.strip()]
            else:
                current[key] = _scalar(val)
    if current:
        users.append(current)
    return users


def _scalar(val: str) -> Any:
    if val in ("null", "~", ""):
        return None
    if (val.startswith('"') and val.endswith('"')) or (
        val.startswith("'") and val.endswith("'")
    ):
        return val[1:-1]
    if val.startswith("#"):
        return None
    # strip inline comment
    if "  #" in val:
        val = val.split("  #", 1)[0].strip()
    return val


def load_users(path: Path = USERS) -> list[dict[str, Any]]:
    return _parse_simple_users_yaml(path.read_text(encoding="utf-8"))


def person_id_for_wiki_name(wiki_person: str) -> str | None:
    for user in load_users():
        if user.get("wiki_person") == wiki_person or user.get("display_name") == wiki_person:
            return str(user["id"])
        if user.get("id") == wiki_person:
            return str(user["id"])
    return None


def wiki_person_for_id(person_id: str) -> str | None:
    for user in load_users():
        if user.get("id") == person_id:
            wp = user.get("wiki_person")
            if wp:
                return str(wp)
            return str(user.get("display_name") or person_id)
    return None


def known_person_ids() -> set[str]:
    return {str(u["id"]) for u in load_users() if u.get("id")}


def uca_identity_urn(person_id: str) -> str:
    return f"urn:uca:dder:identity:{person_id}"

from __future__ import annotations

from typing import Any


def _to_clean_str(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _normalize_str_list(value: Any) -> list[str]:
    def _split_scalar(item: Any) -> list[str]:
        text = _to_clean_str(item)
        if not text:
            return []
        parts = text.replace("；", ";").split(";")
        return [part.strip() for part in parts if part.strip()]

    if value is None:
        return []

    if isinstance(value, (list, tuple, set)):
        items = []
        for item in value:
            items.extend(_split_scalar(item))
        return items

    return _split_scalar(value)


def _normalize_confidence(value: Any) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0.0
    if number < 0:
        return 0.0
    if number > 1:
        return 1.0
    return number


def normalize_item(raw: dict[str, Any]) -> dict[str, Any]:
    return {
        "title": _to_clean_str(raw.get("title")),
        "source_url": _to_clean_str(raw.get("source_url")),
        "publish_time": _to_clean_str(raw.get("publish_time")),
        "core_points": _normalize_str_list(raw.get("core_points")),
        "key_facts": _normalize_str_list(raw.get("key_facts")),
        "conclusion": _to_clean_str(raw.get("conclusion")),
        "evidence_snippets": _normalize_str_list(raw.get("evidence_snippets")),
        "confidence": _normalize_confidence(raw.get("confidence")),
    }

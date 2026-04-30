from __future__ import annotations


def _clean_text(text: str, *, limit: int = 120) -> str:
    compact = " ".join(text.strip().split())
    if not compact:
        return "No content provided."
    if len(compact) <= limit:
        return compact
    return f"{compact[:limit].rstrip()}..."


def summarize_texts(texts: list[str]) -> str:
    cleaned = [_clean_text(text) for text in texts if isinstance(text, str) and text.strip()]

    if not cleaned:
        return "Summary based on 0 text(s).\nPoint 1: No content provided.\nPoint 2: No additional evidence."

    first_point = cleaned[0]
    second_point = cleaned[1] if len(cleaned) > 1 else "No additional evidence."

    return (
        f"Summary based on {len(cleaned)} text(s).\n"
        f"Point 1: {first_point}\n"
        f"Point 2: {second_point}"
    )

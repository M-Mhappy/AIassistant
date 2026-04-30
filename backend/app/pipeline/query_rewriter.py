from __future__ import annotations


def rewrite_queries(task: str) -> list[str]:
    normalized = " ".join(task.strip().split())
    if not normalized:
        normalized = "research topic"

    return [
        normalized,
        f"{normalized} latest updates",
        f"{normalized} practical guide",
    ]

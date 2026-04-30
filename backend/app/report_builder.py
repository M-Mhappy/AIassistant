from __future__ import annotations

from pathlib import Path

from app import job_store


def build_report_markdown(
    *,
    job_id: str,
    task: str,
    language: str,
    summary: str,
    extracted_items: list[dict],
) -> str:
    lines = [
        "# Research Report",
        "",
        f"- Job ID: {job_id}",
        f"- Task: {task}",
        f"- Language: {language}",
        "",
        "## Summary",
        "",
        summary.strip() or "No summary generated.",
        "",
        "## Extracted Items",
        "",
    ]

    if not extracted_items:
        lines.append("No extracted items.")
    else:
        for index, item in enumerate(extracted_items, start=1):
            title = str(item.get("title", "")).strip() or "Untitled"
            source_url = str(item.get("source_url", "")).strip() or "N/A"
            conclusion = str(item.get("conclusion", "")).strip() or "N/A"
            lines.extend(
                [
                    f"### Item {index}: {title}",
                    f"- Source: {source_url}",
                    f"- Conclusion: {conclusion}",
                    "",
                ]
            )

    return "\n".join(lines).rstrip() + "\n"


def save_report_files(job_id: str, report_markdown: str) -> dict[str, str]:
    report_md_path, report_pdf_path = report_file_paths(job_id)
    report_md_path.parent.mkdir(parents=True, exist_ok=True)

    report_md_path.write_text(report_markdown, encoding="utf-8")
    report_pdf_path.write_bytes(_build_placeholder_pdf_bytes())

    return {
        "report_md": str(report_md_path),
        "report_pdf": str(report_pdf_path),
    }


def report_file_paths(job_id: str) -> tuple[Path, Path]:
    artifact_dir = job_store.JOBS_ROOT / job_id / "artifacts"
    return artifact_dir / "report.md", artifact_dir / "report.pdf"


def _build_placeholder_pdf_bytes() -> bytes:
    # MVP: keep a deterministic, tiny placeholder PDF artifact.
    return (
        b"%PDF-1.4\n"
        b"1 0 obj\n"
        b"<< /Type /Catalog /Pages 2 0 R >>\n"
        b"endobj\n"
        b"2 0 obj\n"
        b"<< /Type /Pages /Count 0 >>\n"
        b"endobj\n"
        b"trailer\n"
        b"<< /Root 1 0 R >>\n"
        b"%%EOF\n"
    )

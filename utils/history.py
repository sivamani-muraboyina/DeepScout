import json
import os
from datetime import datetime
from pathlib import Path

HISTORY_DIR = Path("data/reports")


def ensure_history_dir():
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)


def save_report(query: str, report: str, sources: list[dict], mode: str) -> str:
    """Save a research report to local JSON storage. Returns the saved filename."""
    ensure_history_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_query = "".join(c if c.isalnum() or c in " _-" else "" for c in query)[:40].strip().replace(" ", "_")
    filename = f"{timestamp}_{safe_query}.json"
    filepath = HISTORY_DIR / filename

    data = {
        "query": query,
        "report": report,
        "mode": mode,
        "sources": sources,
        "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source_count": len(sources)
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return filename


def load_all_reports() -> list[dict]:
    """Load all saved reports as a list, sorted newest first."""
    ensure_history_dir()
    reports = []
    for fp in sorted(HISTORY_DIR.glob("*.json"), reverse=True):
        try:
            with open(fp, "r", encoding="utf-8") as f:
                data = json.load(f)
                data["filename"] = fp.name
                reports.append(data)
        except Exception:
            continue
    return reports


def load_report(filename: str) -> dict | None:
    """Load a single report by filename."""
    filepath = HISTORY_DIR / filename
    if not filepath.exists():
        return None
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def delete_report(filename: str) -> bool:
    """Delete a saved report. Returns True if successful."""
    filepath = HISTORY_DIR / filename
    if filepath.exists():
        filepath.unlink()
        return True
    return False


def get_history_stats() -> dict:
    """Return stats about saved research history."""
    reports = load_all_reports()
    if not reports:
        return {"total": 0, "modes": {}, "latest": None}

    modes = {}
    for r in reports:
        m = r.get("mode", "unknown")
        modes[m] = modes.get(m, 0) + 1

    return {
        "total": len(reports),
        "modes": modes,
        "latest": reports[0].get("saved_at") if reports else None
    }

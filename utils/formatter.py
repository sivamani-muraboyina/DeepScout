from datetime import datetime


def format_report_header(query: str, mode: str, source_count: int) -> str:
    mode_labels = {
        "summary": "Summary Report",
        "deep_dive": "Deep Dive Report",
        "bullets": "Key Findings"
    }
    label = mode_labels.get(mode, "Research Report")
    timestamp = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    return f"## {label}: {query}\n*Generated on {timestamp} · {source_count} sources analyzed*\n\n---\n\n"


def format_sources_panel(sources: list[dict]) -> str:
    """Format sources into a readable panel grouped by credibility."""
    if not sources:
        return ""

    high = [s for s in sources if s.get("credibility_tier") == "high"]
    medium = [s for s in sources if s.get("credibility_tier") == "medium"]
    low = [s for s in sources if s.get("credibility_tier") == "low"]

    lines = ["### 📚 Sources Used\n"]

    if high:
        lines.append("**🟢 High Credibility**")
        for s in high[:5]:
            lines.append(f"- [{s.get('title', s.get('domain', 'Source'))}]({s.get('url', '#')}) — `{s.get('domain', '')}`")

    if medium:
        lines.append("\n**🟡 Medium Credibility**")
        for s in medium[:4]:
            lines.append(f"- [{s.get('title', s.get('domain', 'Source'))}]({s.get('url', '#')}) — `{s.get('domain', '')}`")

    if low:
        lines.append("\n**🔴 Lower Credibility**")
        for s in low[:2]:
            lines.append(f"- [{s.get('title', s.get('domain', 'Source'))}]({s.get('url', '#')}) — `{s.get('domain', '')}`")

    return "\n".join(lines)


def get_credibility_summary(sources: list[dict]) -> dict:
    """Return a summary dict of source credibility stats."""
    total = len(sources)
    if total == 0:
        return {"total": 0, "high": 0, "medium": 0, "low": 0, "avg_score": 0}

    high = sum(1 for s in sources if s.get("credibility_tier") == "high")
    medium = sum(1 for s in sources if s.get("credibility_tier") == "medium")
    low = sum(1 for s in sources if s.get("credibility_tier") == "low")
    avg = sum(s.get("credibility_score", 50) for s in sources) / total

    return {
        "total": total,
        "high": high,
        "medium": medium,
        "low": low,
        "avg_score": round(avg, 1)
    }

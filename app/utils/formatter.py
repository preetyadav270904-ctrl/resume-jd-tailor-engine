from app.schemas import AnalysisResult


def to_markdown(result: AnalysisResult) -> str:
    """Renders structured analysis result into clean Markdown."""
    lines = [
        "# Resume Match Analysis Report",
        "",
        f"**Match Rating:** `{result.match_score} / 100`",
        "",
        "## Skill Alignment",
        f"- **Matched:** {', '.join(result.matching_skills) if result.matching_skills else 'None'}",
        f"- **Missing:** {', '.join(result.missing_skills) if result.missing_skills else 'None'}",
        "",
        "## Experience Optimization (X-Y-Z Format)",
    ]

    for idx, bullet in enumerate(result.tailored_bullets,
                                 start=1):
        lines.extend([
            f"### #{idx}",
            f"- **Before:** {bullet.original}",
            f"- **After:** {bullet.rewritten}",
            f"- *Impact:* {bullet.reasoning}",
            "",
        ])

    lines.append("## Recruiter Observations")
    for note in result.recruiter_notes:
        lines.append(f"- {note}")

    return "\n".join(lines)
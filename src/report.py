from src.rewrite import suggested_edits


def build_report(match_score: float, gaps: list[str], issues: list[tuple[str, str]], matched=None, words=None) -> str:
    lines = [
        "AI Resume Analyzer Report",
        "=" * 28,
        f"Match Score: {match_score * 100:.1f} / 100",
        "The score estimates how closely the meaning of both texts aligns.",
        "",
    ]
    if words is not None:
        lines.extend([f"Résumé words: {words:,}", f"Job terms found: {len(matched)} of {len(matched) + len(gaps)}", ""])
    if matched is not None:
        lines.extend(["Found in both texts", ", ".join(matched) or "No shared terms identified.", ""])
    lines.extend(["Job terms to review", ", ".join(gaps) or "No missing terms detected.", "",
                  "ATS & formatting checks"])
    lines.extend(f"- {label}: {detail}" for label, detail in issues)
    if not issues:
        lines.append("No obvious issues detected.")
    lines.extend(["", "Suggested edits"])
    lines.extend(f"- {tip}" for tip in suggested_edits(matched or [], gaps, issues))
    return "\n".join(lines)

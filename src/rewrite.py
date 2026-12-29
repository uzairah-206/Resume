def suggested_edits(matched: list[str], missing: list[str], issues: list[tuple[str, str]]) -> list[str]:
    tips = []
    for label, detail in issues:
        if label == "Contact Info":
            tips.append(detail)
    if matched:
        skill = matched[0]
        tips.append(f"Give {skill} a concrete example. Try “Used {skill} to [action], which led to [verified outcome].”")
    if missing:
        terms = ", ".join(missing[:3])
        tips.append(f"Review {terms} against the job requirements. Add a term only if you can describe how you used it.")
    if not matched or not missing:
        tips.append("Choose one responsibility and describe what changed. Use a measured result, a time saving or the number of people served.")
    return tips


def suggest_bullets(role_title, jd_text, existing_bullets, missing_keywords):
    return suggested_edits([], missing_keywords, [])

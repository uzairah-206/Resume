import re

def basic_ats_checks(resume_text: str, filename: str = "resume.pdf"):
    checks = []

    # filename hygiene (spaces can be messy)
    if re.search(r"\s", filename):
        checks.append(("Filename", "Replace spaces with hyphens or underscores so the filename is easy to share."))

    # contact info (very naive checks)
    if not re.search(r"\b[\w\.-]+@[\w\.-]+\.[A-Za-z]{2,}\b", resume_text):
        checks.append(("Contact Info", "Check that your email address appears as selectable text."))
    if not re.search(r"linkedin\.com/in/", resume_text, re.I):
        checks.append(("LinkedIn", "If you use LinkedIn, include your public profile URL in the header."))

    # length heuristic (rough approximation)
    words = len(resume_text.split())
    if words > 900:
        checks.append(("Length", "This résumé exceeds 900 words. Trim repeated duties and prioritize relevant outcomes."))

    sections = {
        "Education": r"education|academic background|qualifications",
        "Skills": r"skills|competencies|technical expertise",
        "Projects": r"projects?|portfolio",
        "Experience": r"experience|employment|work history|career history",
    }
    missing = [name for name, pattern in sections.items()
               if not re.search(rf"\b(?:{pattern})\b", resume_text, re.I)]
    if missing:
        checks.append(("Sections", "Check for clear headings where relevant. We couldn’t find " + ", ".join(missing) + "."))

    return checks

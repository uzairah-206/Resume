import re
from collections import Counter

from sklearn.metrics.pairwise import cosine_similarity


def similarity(a_vec, b_vec) -> float:
    return float(cosine_similarity([a_vec], [b_vec])[0][0])


# Match complete phrases before individual words, keeping the job's spelling.
ALIASES = {
    "react.js": "react", "reactjs": "react", "nodejs": "node.js",
    "js": "javascript", "ts": "typescript",
    "restful": "rest", "rest api": "rest", "rest apis": "rest",
    "restful api": "rest", "restful apis": "rest", "apis": "api",
    "amazon web services": "aws", "google cloud platform": "gcp",
    "object oriented programming": "oop", "problem solving": "problem solving",
    "data structures": "data structures", "data analysis": "data analysis",
    "machine learning": "machine learning", "project management": "project management",
    "power bi": "power bi", "communication skills": "communication",
    "software engineering": "software engineering",
    "cloud services": "cloud services", "ci/cd": "ci/cd", "ci cd": "ci/cd",
    "front end": "frontend", "back end": "backend",
}
TERMS = re.compile(
    r"(?<!\w)(?:" + "|".join(re.escape(k).replace(r"\ ", r"[\s-]+")
                              for k in sorted(ALIASES, key=len, reverse=True))
    + r")(?!\w)|\.net\b|[a-z][a-z0-9]*(?:\.[a-z0-9]+)*(?:\+\+|#)?", re.I
)
STOP = set("""
a an and as at be by can do for from has have in into is it of on or our per that the this
to we will with you your are about also any all who their they than more such using use
job role work team years year experience skills strong good excellent required preferred
requirements responsibilities qualifications ability must knowledge understanding familiarity
exposure including looking seek seeking position candidate company join opportunity equal
employer benefits salary plus based minimum least proven description working environment
software engineer engineers intern internship summer senior junior build ship
features write clean tested code contribute services solid related field degree
""".split())
PRIORITY = set("""
python javascript typescript react node.js sql rest api aws gcp ec2 s3 lambda docker github
ci/cd c++ c# .net java oop excel tableau salesforce kubernetes ai ml ui ux hr erp crm
""".split()).union(ALIASES.values())


def terms(text):
    for match in TERMS.finditer(text):
        label = match.group()
        key = re.sub(r"[\s-]+", " ", label.lower())
        key = ALIASES.get(key, key)
        if key in {"go", "r"} and label not in {"Go", "R"}:
            continue
        if key not in STOP and (len(key) > 2 or key in PRIORITY or key in {"go", "r"}):
            yield key, label


def compare_keywords(jd_text, resume_text):
    labels = {}
    counts = Counter()
    for key, label in terms(jd_text):
        labels.setdefault(key, label)
        counts[key] += 1
    present = {key for key, _ in terms(resume_text)}
    matched, missing = [], []
    for key in sorted(labels, key=lambda k: (k not in PRIORITY, -counts[k])):
        (matched if key in present else missing).append(labels[key])
    return matched, missing


def keyword_gap(jd_text: str, resume_text: str, top_k: int = 25):
    return compare_keywords(jd_text, resume_text)[1][:top_k]

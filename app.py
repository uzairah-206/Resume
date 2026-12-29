from html import escape
from pathlib import Path

import streamlit as st

from src.ats import basic_ats_checks
from src.extract import clean_text, read_pdf
from src.match import compare_keywords, similarity
from src.report import build_report
from src.rewrite import suggested_edits

ROOT = Path(__file__).parent
st.set_page_config(page_title="ResumeLens | AI Resume Analyzer", page_icon=":material/description:", layout="wide")
st.html(ROOT / "style.css")


def clear_results():
    st.session_state.pop("results", None)


def use_sample():
    st.session_state.job = (ROOT / "sample_data/jd_swe_intern.txt").read_text(encoding="utf-8").strip()
    clear_results()


@st.dialog("How it works")
def show_help():
    st.markdown("""
1. **Upload a résumé** with selectable text and paste the job description.
2. **Analyze the match.** The app uses all-MiniLM-L6-v2 and cosine similarity to measure how closely the texts match. Hiring decisions depend on other factors too.
3. **Review your report.** Check missing terms and basic applicant tracking system (ATS) recommendations. Use only accurate details in your application.

Built by Daanish Shaikh.
    """)


def analyze(upload, job):
    clear_results()
    try:
        with st.spinner("Reading your résumé…"):
            resume = clean_text(read_pdf(upload))
    except Exception:
        st.error("We couldn’t read this PDF. Try exporting it again without password protection.")
        return
    if not resume:
        st.error("This PDF has no readable text. Upload a résumé with selectable text.")
        return

    with st.spinner("Comparing texts… The first run may download the model."):
        try:
            from src.embed import embed_single

            score = similarity(embed_single(resume), embed_single(job))
        except (ImportError, OSError, RuntimeError):
            st.error("The scoring model couldn’t load. Check your connection and installed dependencies, then retry.")
            return
        matched, gaps = compare_keywords(job, resume)
        st.session_state.results = {
            "score": score,
            "matched": matched,
            "gaps": gaps,
            "issues": basic_ats_checks(resume, filename=upload.name),
            "words": len(resume.split()),
        }


def render_results(score, matched, gaps, issues, words):
    with st.container(key="results", border=True):
        title, download = st.columns([2, 1], vertical_alignment="center")
        title.subheader("Your match report")
        download.download_button(
            "Download report (.txt)", build_report(score, gaps, issues, matched, words).encode("utf-8"),
            file_name="ai_resume_analyzer_report.txt", mime="text/plain",
            icon=":material/download:", width="stretch", on_click="ignore",
        )
        st.html(f"""
        <div class="summary">
            <div class="dial" style="--fill:{min(max(score, 0), 1) * 100}%">
                <strong>{score * 100:.1f}</strong><small>out of 100</small>
            </div>
            <div><strong>Match score</strong>
            <p>How closely the meaning of your résumé aligns with the job description.</p></div>
            <div><strong>{len(matched)} of {len(matched) + len(gaps)}</strong>Job terms found</div>
            <div><strong>{words:,}</strong>Résumé words</div>
        </div>
        """)
        if matched or gaps:
            for label, terms, color in (
                ("Found in your résumé", matched, "found"),
                ("Job terms to review", gaps, "gap"),
            ):
                st.markdown(f"**{label} · {len(terms)}**")
                if terms:
                    st.html(" ".join(f'<span class="keyword {color}">{escape(t)}</span>' for t in terms))
                else:
                    st.caption("None detected.")
        else:
            st.info("Paste a more detailed description to compare job terms.")
        st.caption("Term matching checks wording and common aliases. Review each term in context.")
        st.subheader("Suggested edits")
        for tip in suggested_edits(matched, gaps, issues):
            st.html(f'<div class="edit">{escape(tip)}</div>')
        with st.expander(f"ATS checks · {len(issues)} to review", expanded=bool(issues), icon=":material/fact_check:"):
            for label, detail in issues:
                st.markdown(f"**{label}** — {detail}")
            if not issues:
                st.write("No obvious ATS issues detected.")


with st.container(key="navbar", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
    st.html('<div class="brand"><span class="logo" aria-hidden="true"></span>ResumeLens</div>', width="content")
    if st.button("How it works", icon=":material/help_outline:", type="tertiary"):
        show_help()

if "results" in st.session_state:
    render_results(**st.session_state.results)
    if st.session_state.pop("scroll_to_results", False):
        st.html("""
            <script>
                requestAnimationFrame(() => {
                    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
                    document.querySelector(".st-key-results")?.scrollIntoView({
                        behavior: reduced ? "instant" : "smooth",
                        block: "start"
                    });
                });
            </script>
        """, unsafe_allow_javascript=True)
else:
    st.html("""
    <div class="intro">
        <div>
            <h1>AI Resume <span>Analyzer</span></h1>
            <p>Compare your résumé with a job description to find keyword gaps and get practical edits.</p>
        </div>
        <div class="art" aria-hidden="true">
            <div class="paper"><i></i></div>
            <span>check</span>
        </div>
    </div>
    """)

resume_column, job_column = st.columns(2, gap="medium")
with resume_column, st.container(key="resume", border=True):
    st.html('<h2><span aria-hidden="true">description</span>Your résumé</h2>')
    upload = st.file_uploader("Upload your résumé", type=["pdf"], label_visibility="collapsed",
                              on_change=clear_results, key="pdf")

with job_column, st.container(key="description", border=True):
    st.html('<h2><span aria-hidden="true">work_outline</span>Job description</h2>')
    job = st.text_area("Job description", height=198, key="job", on_change=clear_results,
                       label_visibility="collapsed", placeholder="Paste the job description here…")
    sample, count = st.columns([3, 2], vertical_alignment="center")
    sample.button("Use sample job", type="tertiary", icon=":material/auto_awesome:", on_click=use_sample)
    count.caption(f"{len(job.split()):,} words")

with st.container(key="action"):
    if st.button("Analyze résumé", type="primary", icon=":material/analytics:", width="stretch"):
        if not clean_text(job):
            st.error("Paste a job description or use the sample job.")
        elif upload is None:
            st.error("Upload your résumé as a PDF.")
        else:
            analyze(upload, clean_text(job))
            if "results" in st.session_state:
                st.session_state.scroll_to_results = True
                st.rerun()

if "results" not in st.session_state:
    st.html("""
    <div class="features">
        <div><span aria-hidden="true">donut_large</span><strong>Match score</strong>See how closely your résumé fits.</div>
        <div><span aria-hidden="true">key</span><strong>Keyword gaps</strong>Find terms missing from your résumé.</div>
        <div><span aria-hidden="true">fact_check</span><strong>ATS checks</strong>Spot missing sections and details.</div>
    </div>
    """)

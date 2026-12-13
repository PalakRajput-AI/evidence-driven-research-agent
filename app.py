import html
import re
import tempfile
from pathlib import Path

import streamlit as st

from app.research import answer_research_question
from app.pdf_generator import generate_research_pdf


st.set_page_config(
    page_title="ResearchIQ | Evidence-Driven Research",
    page_icon="🔍",
    layout="wide"
)


# --------------------------------------------------
# 1. STYLE
# --------------------------------------------------

st.markdown("""
<style>
    .block-container { max-width: 1080px; padding-top: 3.5rem; }

    .hero {
        border-radius: 26px;
        padding: 46px 36px 40px 36px;
        margin-bottom: 26px;
        text-align: center;
        border: 1px solid rgba(255,255,255,.12);
        box-shadow: 0 18px 45px rgba(79,70,229,.35);
        background:
            radial-gradient(circle at 12% 15%, rgba(34,211,238,.50), transparent 38%),
            radial-gradient(circle at 88% 85%, rgba(236,72,153,.48), transparent 42%),
            linear-gradient(135deg, #0b1026, #2e2a78);
    }
    .brand { display: flex; justify-content: center; align-items: center; gap: 18px; }
    .logo {
        width: 68px; height: 68px; border-radius: 20px;
        display: grid; place-items: center; font-size: 34px;
        background: linear-gradient(135deg, #22d3ee, #6366f1 55%, #ec4899);
        box-shadow: 0 0 28px rgba(99,102,241,.75);
    }
    .name {
        color: #fff; font-size: 58px; font-weight: 900;
        letter-spacing: -1.5px; line-height: 1;
    }
    .name b {
        font-weight: 900;
        background: linear-gradient(90deg, #22d3ee, #a78bfa, #f472b6);
        -webkit-background-clip: text; background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .tagline { color: #dbe4ff; font-size: 18px; margin: 14px 0 20px 0; }
    .chip {
        display: inline-block; color: #e0e7ff; font-size: 13px;
        border: 1px solid rgba(255,255,255,.28);
        background: rgba(255,255,255,.10);
        border-radius: 999px; padding: 6px 15px; margin: 4px;
    }
    @media (max-width: 600px) {
        .name { font-size: 40px; }
        .logo { width: 50px; height: 50px; font-size: 25px; }
    }

    .summary {
        display: flex; flex-wrap: wrap; gap: 28px; align-items: center;
        border: 1px solid rgba(99,102,241,.35);
        border-radius: 22px; padding: 26px 28px; margin-bottom: 18px;
        background: linear-gradient(135deg,
            rgba(99,102,241,.12), rgba(236,72,153,.07));
        box-shadow: 0 10px 30px rgba(79,70,229,.14);
    }
    .ring {
        width: 156px; height: 156px; border-radius: 50%;
        display: grid; place-items: center; position: relative;
    }
    .ring span { position: relative; font-size: 31px; font-weight: 800; }
    .ring i {
        position: absolute; inset: 0; border-radius: 50%;
        -webkit-mask: radial-gradient(closest-side, transparent 77%, #000 78%);
        mask: radial-gradient(closest-side, transparent 77%, #000 78%);
    }
    .tiles {
        flex: 1; min-width: 260px; display: grid;
        grid-template-columns: repeat(2, 1fr); gap: 14px;
    }
    .tile {
        border-radius: 16px; padding: 14px 18px;
        border: 1px solid color-mix(in srgb, var(--accent) 45%, transparent);
        background: linear-gradient(140deg,
            color-mix(in srgb, var(--accent) 20%, transparent),
            color-mix(in srgb, var(--accent) 5%, transparent));
        transition: transform .2s, box-shadow .2s;
    }
    .tile b { display: block; font-size: 32px; line-height: 1.2; color: var(--accent); }
    .tile span { font-size: 13px; font-weight: 600; }

    .card {
        border: 1px solid color-mix(in srgb, var(--accent) 35%, transparent);
        border-left: 6px solid var(--accent);
        border-radius: 16px; padding: 18px 22px; margin: 16px 0 6px 0;
        background: linear-gradient(120deg,
            color-mix(in srgb, var(--accent) 11%, transparent), transparent 65%);
        transition: transform .2s, box-shadow .2s;
    }
    .card:hover, .tile:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 24px color-mix(in srgb, var(--accent) 28%, transparent);
    }
    .badge {
        color: var(--accent); border: 1px solid var(--accent);
        border-radius: 999px; padding: 2px 10px;
        font-size: 12px; font-weight: 700;
    }
    .claim { font-size: 17px; font-weight: 600; margin: 10px 0 4px 0; }
    .muted { opacity: .7; font-size: 14px; }
    mark {
        background: rgba(250,204,21,.38); color: inherit;
        border-radius: 3px; padding: 0 2px;
    }

    button[kind="primary"], button[data-testid="stBaseButton-primary"] {
        background: linear-gradient(90deg, #4f46e5, #db2777) !important;
        border: 0 !important; color: #fff !important;
    }
    [data-testid="stTab"][aria-selected="true"],
    [data-testid="stTab"][aria-selected="true"] * { color: #6366f1 !important; }
    .react-aria-SelectionIndicator { background-color: #6366f1 !important; }

    div.stButton > button, div.stDownloadButton > button {
        border-radius: 14px; font-weight: 600; min-height: 46px;
        transition: transform .2s, box-shadow .2s, border-color .2s;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        transform: translateY(-2px);
        border-color: #6366f1;
        box-shadow: 0 8px 20px rgba(99,102,241,.28);
    }
    [data-testid="stTextArea"] [data-baseweb="base-input"],
    [data-testid="stTextAreaRootElement"] {
        border-radius: 14px;
    }
</style>
""", unsafe_allow_html=True)


# status: (icon, label, colour)
STATUSES = {
    "SUPPORTED": ("✅", "Supported", "#16a34a"),
    "PARTIALLY SUPPORTED": ("🟡", "Partially supported", "#d97706"),
    "CONTRADICTED": ("❌", "Contradicted", "#dc2626"),
    "INSUFFICIENT EVIDENCE": ("⚪", "Insufficient evidence", "#64748b")
}

# Button label: full question
EXAMPLES = {
    "🎓 AI in education": "Applications of Generative AI in education",
    "🩺 AI in healthcare": "How does AI help in early disease detection?",
    "🏠 Remote vs office": "Is remote work more productive than office work?"
}


# --------------------------------------------------
# 2. HELPERS
# --------------------------------------------------

def use_example(text):
    st.session_state["question"] = text


def open_history(item):
    st.session_state["result"] = item
    st.session_state["question"] = item["question"]


def stem(word):
    return word.lower().rstrip("s")[:6]


def highlight(passage, claim):
    """Mark the words of the passage that also appear in the claim."""
    wanted = {stem(w) for w in re.findall(r"[A-Za-z0-9]+", claim) if len(w) > 3}
    pieces = re.split(r"([A-Za-z0-9]+)", passage)

    return "".join(
        f"<mark>{p}</mark>" if len(p) > 3 and stem(p) in wanted
        else html.escape(p).replace("$", "&#36;")
        for p in pieces
    )


def safe(text):
    return html.escape(str(text)).replace("$", "&#36;")


def make_pdf(question, report, verification):
    with tempfile.TemporaryDirectory() as temp_dir:
        pdf_path = Path(temp_dir) / "report.pdf"
        generate_research_pdf(
            question=question,
            report=report,
            verification=verification or {},
            filename=str(pdf_path)
        )
        return pdf_path.read_bytes()


def show_summary(claims, score):
    colour = "#16a34a" if score >= 75 else "#d97706" if score >= 50 else "#dc2626"
    tiles = ""

    for status, (icon, label, tile_colour) in STATUSES.items():
        count = sum(c.get("status") == status for c in claims)
        tiles += (
            f'<div class="tile" style="--accent:{tile_colour}">'
            f'<b>{count}</b><span>{icon} {label}</span></div>'
        )

    st.markdown(
        f'<div class="summary">'
        f'<div style="text-align:center">'
        f'<div class="ring"><i style="background:conic-gradient({colour} {score}%,'
        f'rgba(100,116,139,.2) 0)"></i><span>{score:g}%</span></div>'
        f'<div class="muted">Support score</div></div>'
        f'<div class="tiles">{tiles}</div></div>',
        unsafe_allow_html=True
    )


def show_claim(number, claim):
    status = claim.get("status", "INSUFFICIENT EVIDENCE")
    icon, label, colour = STATUSES.get(status, STATUSES["INSUFFICIENT EVIDENCE"])

    st.markdown(
        f'<div class="card" style="--accent:{colour}">'
        f'<span class="badge">{icon} {label}</span>'
        f'<div class="claim">{number}. {safe(claim.get("claim", ""))}</div>'
        f'<div class="muted">{safe(claim.get("reason", ""))}</div></div>',
        unsafe_allow_html=True
    )

    passage = claim.get("evidence_excerpt", "")

    if passage:
        with st.expander("🔦 See highlighted evidence"):
            st.markdown(
                f'<div>{highlight(passage, claim.get("claim", ""))}</div>',
                unsafe_allow_html=True
            )
            url = claim.get("source_url", "")
            if url.startswith(("http://", "https://")):
                st.link_button("Open original source", url)
                st.caption(claim.get("source_title", ""))


def show_sources(claims):
    """Rank sources by how many claims they back."""
    sources = {}

    for claim in claims:
        url = claim.get("source_url", "")
        if url.startswith(("http://", "https://")):
            item = sources.setdefault(
                url, {"title": claim.get("source_title") or url, "claims": 0}
            )
            item["claims"] += 1

    if not sources:
        st.info("No sources were matched to the claims.")
        return

    ranked = sorted(sources.items(), key=lambda s: s[1]["claims"], reverse=True)

    for url, item in ranked:
        st.markdown(
            f'<div class="card" style="--accent:#4f46e5">'
            f'<div class="claim"><a href="{html.escape(url)}" target="_blank">'
            f'{safe(item["title"])}</a></div>'
            f'<div class="muted">Evidence for {item["claims"]} of '
            f'{len(claims)} claims</div></div>',
            unsafe_allow_html=True
        )


# --------------------------------------------------
# 3. SIDEBAR
# --------------------------------------------------

history = st.session_state.setdefault("history", [])

with st.sidebar:

    st.title("🔍 ResearchIQ")
    st.caption("Evidence-driven research assistant")
    st.divider()

    st.subheader("🕘 Recent research")

    if not history:
        st.caption("Your searches from this session appear here.")

    for index, item in enumerate(history):
        st.button(
            item["question"],
            key=f"history_{index}",
            on_click=open_history,
            args=(item,),
            use_container_width=True
        )

    st.divider()
    st.caption("Powered by Groq and Tavily")


# --------------------------------------------------
# 4. HEADER AND INPUT
# --------------------------------------------------

st.markdown(
    '<div class="hero">'
    '<div class="brand"><div class="logo">🔍</div>'
    '<div class="name">Research<b>IQ</b></div></div>'
    "<div class=\"tagline\">Don't just get an answer. See the evidence behind it.</div>"
    '<span class="chip">🔎 Web search</span>'
    '<span class="chip">🤖 AI report</span>'
    '<span class="chip">🧾 Claim checking</span>'
    '<span class="chip">🔦 Evidence highlighter</span></div>',
    unsafe_allow_html=True
)

question = st.text_area(
    "What would you like to research?",
    key="question",
    placeholder="Type your research question here...",
    height=90
)

for column, (label, text) in zip(st.columns(len(EXAMPLES)), EXAMPLES.items()):
    column.button(
        label, on_click=use_example, args=(text,), use_container_width=True
    )

start = st.button(
    "🚀 Start Research", type="primary", use_container_width=True
)


# --------------------------------------------------
# 5. RUN RESEARCH
# --------------------------------------------------

if start:

    st.session_state.pop("result", None)

    if not question.strip():
        st.warning("Please enter a research question.")

    else:
        try:
            with st.spinner("Searching, writing and checking evidence..."):
                report, verification = answer_research_question(
                    question.strip()
                )

            result = {
                "question": question.strip(),
                "report": report,
                "verification": verification
            }
            st.session_state["result"] = result
            st.session_state["history"] = [result] + history[:4]
            # Redraw so the sidebar shows the new search
            st.rerun()

        except Exception as error:
            st.error("An error occurred while running ResearchIQ.")
            st.exception(error)


# --------------------------------------------------
# 6. RESULTS
# --------------------------------------------------

result = st.session_state.get("result")

if result:

    report = result["report"]
    verification = result["verification"]
    claims = (verification or {}).get("claims", [])

    st.divider()
    st.subheader(result["question"])

    if verification:
        score = verification.get("quality_report", {}).get("quality_score", 0)
        show_summary(claims, score)
    else:
        st.warning("Verification could not be completed.")

    report_tab, evidence_tab, source_tab, download_tab = st.tabs(
        ["📄 Report", "🔦 Evidence", "🏆 Sources", "⬇️ Download"]
    )

    with report_tab:
        st.markdown(
            report.replace("<br>", " · ")
            .replace("<br/>", " · ")
            .replace("<br />", " · ")
        )

    with evidence_tab:

        st.caption(
            "Yellow words appear in both the claim and the evidence. "
            "An AI makes the verdicts, so check the original sources."
        )

        choice = st.selectbox("Show", ["All claims"] + list(STATUSES))

        for number, claim in enumerate(claims, start=1):
            if choice in ("All claims", claim.get("status")):
                show_claim(number, claim)

    with source_tab:
        show_sources(claims)

    with download_tab:

        st.download_button(
            "📝 Download as text",
            data=report,
            file_name="researchiq_report.txt",
            mime="text/plain",
            on_click="ignore",
            use_container_width=True
        )

        try:
            st.download_button(
                "📄 Download as PDF",
                data=make_pdf(result["question"], report, verification),
                file_name="ResearchIQ_Report.pdf",
                mime="application/pdf",
                on_click="ignore",
                use_container_width=True
            )
        except Exception as error:
            st.error(f"Could not create the PDF: {error}")


st.divider()
st.caption(
    "ResearchIQ | Always review original sources before relying on findings."
)
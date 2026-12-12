import tempfile
from pathlib import Path

import streamlit as st

from app.research import answer_research_question
from app.pdf_generator import generate_research_pdf


st.set_page_config(
    page_title="ResearchIQ | AI Research Assistant",
    page_icon="🔍",
    layout="wide"
)


# --------------------------------------------------
# 1. STYLE
# --------------------------------------------------

st.markdown("""
<style>
    .block-container { max-width: 1050px; padding-top: 3.5rem; }

    .hero {
        background: linear-gradient(120deg, #1e3a8a, #4f46e5 60%, #7c3aed);
        border-radius: 18px;
        padding: 34px 38px;
        margin-bottom: 26px;
    }
    .hero h1 { color: #fff; font-size: 40px; margin: 0; padding: 0; }
    .hero p { color: #e0e7ff; font-size: 17px; margin: 8px 0 0 0; }

    div[data-testid="stMetric"] {
        border: 1px solid rgba(100, 116, 139, 0.25);
        border-radius: 14px;
        padding: 16px 18px;
        background: rgba(99, 102, 241, 0.06);
    }

    div.stButton > button, div.stDownloadButton > button {
        border-radius: 10px;
        font-weight: 600;
    }

    button[kind="primary"], button[data-testid="stBaseButton-primary"] {
        background: #4f46e5 !important;
        border-color: #4f46e5 !important;
        color: #fff !important;
    }

    [data-testid="stTab"][aria-selected="true"],
    [data-testid="stTab"][aria-selected="true"] * { color: #4f46e5 !important; }
    div[data-baseweb="tab-highlight"],
    .react-aria-SelectionIndicator { background-color: #4f46e5 !important; }

    [data-testid="stProgressBarTrack"] > div {
        background-color: #4f46e5 !important;
    }
</style>
""", unsafe_allow_html=True)


STATUS_ICONS = {
    "SUPPORTED": "✅",
    "PARTIALLY SUPPORTED": "🟡",
    "CONTRADICTED": "❌",
    "INSUFFICIENT EVIDENCE": "⚪"
}

# Button label: full question
EXAMPLES = {
    "🎓 AI in education":
        "Applications of Generative AI in education",
    "🩺 AI in healthcare":
        "How does AI help in early disease detection?",
    "🏠 Remote vs office work":
        "Is remote work more productive than office work?"
}


def use_example(text):
    st.session_state["question"] = text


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


# --------------------------------------------------
# 2. SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("🔍 ResearchIQ")
    st.caption("AI-Powered Research Assistant")
    st.divider()

    st.subheader("How it works")
    st.markdown(
        "1. 🔎 Search the web\n"
        "2. 🤖 Write a report\n"
        "3. 📋 List the key claims\n"
        "4. ✅ Find evidence for each\n"
        "5. 📊 Score the support"
    )

    st.divider()
    st.caption("Powered by Groq and Tavily")


# --------------------------------------------------
# 3. HEADER AND INPUT
# --------------------------------------------------

st.markdown(
    '<div class="hero"><h1>ResearchIQ</h1>'
    '<p>Ask a question. Get a report with evidence you can check.</p></div>',
    unsafe_allow_html=True
)

question = st.text_area(
    "What would you like to research?",
    key="question",
    placeholder="Type your research question here...",
    height=100
)

st.caption("Or try an example:")

for column, (label, text) in zip(st.columns(len(EXAMPLES)), EXAMPLES.items()):
    column.button(
        label,
        on_click=use_example,
        args=(text,),
        use_container_width=True
    )

start = st.button(
    "🔍 Start Research", type="primary", use_container_width=True
)


# --------------------------------------------------
# 4. RUN RESEARCH (result is kept between clicks)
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
            st.session_state["result"] = {
                "question": question.strip(),
                "report": report,
                "verification": verification
            }
        except Exception as error:
            st.error("An error occurred while running ResearchIQ.")
            st.exception(error)


# --------------------------------------------------
# 5. RESULTS
# --------------------------------------------------

result = st.session_state.get("result")

if result:

    report = result["report"]
    verification = result["verification"]
    claims = (verification or {}).get("claims", [])

    st.divider()
    st.subheader(result["question"])

    if verification:

        counts = {status: 0 for status in STATUS_ICONS}

        for claim in claims:
            status = claim.get("status", "").upper()
            if status in counts:
                counts[status] += 1

        score = verification.get("quality_report", {}).get("quality_score", 0)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Support Score", f"{score}%")
        col2.metric("✅ Supported", counts["SUPPORTED"])
        col3.metric("🟡 Partial", counts["PARTIALLY SUPPORTED"])
        col4.metric(
            "⚪ Not proven",
            counts["INSUFFICIENT EVIDENCE"] + counts["CONTRADICTED"]
        )

        st.progress(min(score / 100, 1.0))

    report_tab, evidence_tab, download_tab = st.tabs(
        ["📄 Report", "🔎 Evidence", "⬇️ Download"]
    )

    with report_tab:
        st.markdown(
            report.replace("<br>", " · ")
            .replace("<br/>", " · ")
            .replace("<br />", " · ")
        )

    with evidence_tab:

        if not verification:
            st.warning("Verification could not be completed.")

        else:
            st.caption(
                "An AI makes these judgments, so check the original sources."
            )

            choice = st.selectbox("Show", ["All claims"] + list(STATUS_ICONS))

            for number, claim in enumerate(claims, start=1):

                status = claim.get("status", "UNKNOWN").upper()

                if choice != "All claims" and status != choice:
                    continue

                icon = STATUS_ICONS.get(status, "❔")

                with st.expander(
                    f"{icon} Claim {number}: {claim.get('claim', '')}"
                ):
                    st.markdown(f"**Status:** {status.title()}")
                    st.markdown(f"**Reason:** {claim.get('reason', '')}")

                    if claim.get("evidence_excerpt"):
                        st.markdown("**Evidence passage**")
                        st.info(claim["evidence_excerpt"])
                    else:
                        st.warning("No evidence passage found.")

                    if claim.get("source_url"):
                        st.link_button(
                            "Open original source", claim["source_url"]
                        )
                        st.caption(claim.get("source_title", ""))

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
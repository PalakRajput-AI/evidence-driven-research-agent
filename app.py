
import streamlit as st

from app.research import answer_research_question


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="ResearchIQ | AI Research Assistant",
    page_icon="🔍",
    layout="wide"
)


# --------------------------------------------------
# 2. CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

    .main-title {
        font-size: 42px;
        font-weight: 800;
        color: #243B70;
        margin-bottom: 0;
    }

    .subtitle {
        font-size: 17px;
        color: #64748b;
        margin-top: 5px;
    }

    .section-heading {
        color: #243B70;
        font-weight: 700;
    }

    .small-note {
        color: #64748b;
        font-size: 14px;
    }

    div.stButton > button {
        border-radius: 8px;
        font-weight: 600;
        padding: 10px 22px;
    }

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 3. SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("🔍 ResearchIQ")

    st.caption("AI-Powered Research Assistant")

    st.divider()

    st.subheader("About ResearchIQ")

    st.write(
        "ResearchIQ transforms research questions into "
        "structured reports using web search, AI analysis "
        "and evidence-based verification."
    )

    st.divider()

    st.subheader("How it works")

    st.write("1. 🔎 Search relevant web sources")
    st.write("2. 🤖 Generate a research report")
    st.write("3. 📋 Extract important factual claims")
    st.write("4. ✅ Validate evidence and source URLs")
    st.write("5. 📊 Calculate an evidence validation score")

    st.divider()

    st.caption("Powered by Groq AI and Tavily Search")


# --------------------------------------------------
# 4. MAIN HEADER
# --------------------------------------------------

st.markdown(
    '<p class="main-title">ResearchIQ</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">'
    'Evidence-Driven AI Research & Verification System'
    '</p>',
    unsafe_allow_html=True
)

st.write(
    "Turn research questions into structured insights "
    "with traceable sources and claim-level evidence checks."
)

st.divider()


# --------------------------------------------------
# 5. RESEARCH INPUT SECTION
# --------------------------------------------------

st.markdown(
    '<h2 class="section-heading">Start Your Research</h2>',
    unsafe_allow_html=True
)

st.caption(
    "Enter a topic or question to begin your AI-powered research."
)

with st.container(border=True):

    st.subheader("What would you like to research?")

    question = st.text_area(
        "Research question",
        placeholder=(
            "Example: Applications of Artificial Intelligence "
            "in Healthcare: Benefits, Challenges and Future Scope"
        ),
        height=120,
        label_visibility="collapsed"
    )

    st.caption(
        "Tip: Specific questions generally produce more focused results."
    )

    start_research = st.button(
        "🔍 Start Research",
        type="primary",
        use_container_width=True
    )


# --------------------------------------------------
# 6. START RESEARCH WORKFLOW
# --------------------------------------------------

if start_research:

    if not question.strip():

        st.warning("Please enter a research question.")

    else:

        try:

            with st.spinner(
                "ResearchIQ is searching, analyzing and verifying sources..."
            ):

                report, verification = answer_research_question(
                    question.strip()
                )

            st.success("Research completed successfully!")

            # ------------------------------------------
            # 7. RESEARCH REPORT
            # ------------------------------------------

            st.divider()

            st.header("📄 Research Report")

            # Clean literal HTML break tags from model output
            clean_report = (
                report.replace("<br>", " · ")
                .replace("<br/>", " · ")
                .replace("<br />", " · ")
            )

            st.markdown(clean_report)

            # Download report as text
            st.download_button(
                label="⬇️ Download Research Report",
                data=report,
                file_name="researchiq_report.txt",
                mime="text/plain"
            )

            # ------------------------------------------
            # 8. EVIDENCE VERIFICATION
            # ------------------------------------------

            if verification is not None:

                st.divider()

                st.header("🔎 Evidence Verification")

                claims = verification.get("claims", [])

                # Count statuses directly from claim results
                status_counts = {
                    "SUPPORTED": 0,
                    "PARTIALLY SUPPORTED": 0,
                    "CONTRADICTED": 0,
                    "INSUFFICIENT EVIDENCE": 0
                }

                for claim in claims:

                    status = claim.get("status", "").upper()

                    if status in status_counts:
                        status_counts[status] += 1

                total_claims = len(claims)

                # Calculate validated claims using Python checks
                validated_claims = sum(
                    1
                    for claim in claims
                    if claim.get("evidence_valid") is True
                    and claim.get("source_url_valid") is True
                )

                quality_score = (
                    round((validated_claims / total_claims) * 100, 2)
                    if total_claims > 0
                    else 0
                )

                # --------------------------------------
                # 9. QUALITY METRICS
                # --------------------------------------

                st.subheader("Research Quality Overview")

                col1, col2, col3 = st.columns(3)

                with col1:

                    st.metric(
                        "Evidence Validation Score",
                        f"{quality_score}%"
                    )

                with col2:

                    st.metric(
                        "Total Claims",
                        total_claims
                    )

                with col3:

                    st.metric(
                        "Validated Claims",
                        validated_claims
                    )

                st.progress(quality_score / 100)

                st.caption(
                    "This score measures whether evidence excerpts "
                    "and source URLs match the original search results. "
                    "It does not guarantee factual correctness."
                )

                # --------------------------------------
                # 10. VERIFICATION SUMMARY
                # --------------------------------------

                st.subheader("Verification Summary")

                st.write(
                    f"""
                    - **Supported:** {status_counts["SUPPORTED"]}
                    - **Partially Supported:** {status_counts["PARTIALLY SUPPORTED"]}
                    - **Contradicted:** {status_counts["CONTRADICTED"]}
                    - **Insufficient Evidence:** {status_counts["INSUFFICIENT EVIDENCE"]}
                    """
                )

                st.info(
                    "The summary above is calculated from individual "
                    "claim statuses, rather than relying on the AI-generated summary."
                )

                # --------------------------------------
                # 11. CLAIM-WISE VERIFICATION
                # --------------------------------------

                st.divider()

                st.header("📋 Claim-wise Verification")

                for index, claim in enumerate(claims, start=1):

                    status = claim.get(
                        "status",
                        "UNKNOWN"
                    ).upper()

                    # Status icons
                    status_icons = {
                        "SUPPORTED": "✅",
                        "PARTIALLY SUPPORTED": "🟡",
                        "CONTRADICTED": "❌",
                        "INSUFFICIENT EVIDENCE": "⚪"
                    }

                    icon = status_icons.get(status, "❔")

                    with st.expander(
                        f"{icon} Claim {index}: {status}"
                    ):

                        st.markdown("**Claim**")

                        st.write(
                            claim.get("claim", "Not available")
                        )

                        st.markdown("**Evidence Excerpt**")

                        excerpt = claim.get(
                            "evidence_excerpt",
                            ""
                        )

                        if excerpt:
                            st.info(excerpt)
                        else:
                            st.warning("No evidence excerpt available.")

                        st.markdown("**Reason**")

                        st.write(
                            claim.get("reason", "Not available")
                        )

                        st.markdown("**Source Information**")

                        st.write(
                            claim.get("source_title", "Unknown source")
                        )

                        source_url = claim.get("source_url", "")

                        if source_url:
                            st.markdown(
                                f"[Open Original Source]({source_url})"
                            )

                        st.divider()

                        evidence_valid = (
                            claim.get("evidence_valid") is True
                        )

                        url_valid = (
                            claim.get("source_url_valid") is True
                        )

                        st.write(
                            "Evidence Excerpt Valid:",
                            "✅ Yes" if evidence_valid else "❌ No"
                        )

                        st.write(
                            "Source URL Valid:",
                            "✅ Yes" if url_valid else "❌ No"
                        )

            else:

                st.warning(
                    "Research report was generated, but verification "
                    "could not be completed."
                )

        except Exception as error:

            st.error(
                "An error occurred while running ResearchIQ."
            )

            st.exception(error)


# --------------------------------------------------
# 12. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "ResearchIQ | AI-powered research and evidence verification. "
    "Always review original sources before relying on research findings."
)


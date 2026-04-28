"""
LegalMind
Main Streamlit application entry point.
"""

import json
import re
import time
from html import escape
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.auth import AuthStore
from src.core.pdf_utils import extract_text_from_pdf_bytes
from src.data.loader import LegalDatasetLoader
from src.retrieval import SearchEngine

BASE_DIR = Path(__file__).resolve().parent
LAW_SECTIONS_PATH = BASE_DIR / "config" / "law_sections.json"
USERS_DB_PATH = BASE_DIR / "legalmind_users.db"

COLOR_INK = "#122033"
COLOR_MUTED = "#5A6472"
COLOR_GOLD = "#B78A43"
COLOR_GOLD_SOFT = "#E8D7B3"
COLOR_PAPER = "#F6F2EA"
COLOR_PANEL = "rgba(255, 255, 255, 0.78)"
COLOR_PANEL_STRONG = "rgba(255, 255, 255, 0.9)"
COLOR_BORDER = "rgba(18, 32, 51, 0.11)"
COLOR_NAVY = "#18263C"


def safe_metadata(value, default="Not available"):
    """Safely extract and clean metadata values."""
    if value is None:
        return default
    try:
        import math
        if isinstance(value, float) and math.isnan(value):
            return default
    except (TypeError, ValueError):
        pass

    text = str(value).strip()
    if not text or text.lower() in ["nan", "none", ""]:
        return default
    return text


def safe_float(value, default=0.0):
    """Safely convert a value to float."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def format_law_sections(law_sections):
    """Format law sections into a clean list."""

    def _clean_section(section):
        text = safe_metadata(section, "")
        if not text:
            return ""
        text = re.sub(r"\s+", " ", text).strip(" ,;")
        text = re.sub(r"^section\s+", "Section ", text, flags=re.IGNORECASE)
        text = re.sub(r"^sec\.?\s+", "Section ", text, flags=re.IGNORECASE)
        return text[:1].upper() + text[1:] if text else ""

    if isinstance(law_sections, str):
        raw_sections = [section.strip() for section in re.split(r",|;", law_sections) if section.strip()]
    elif isinstance(law_sections, list):
        raw_sections = [str(section).strip() for section in law_sections if str(section).strip()]
    else:
        raw_sections = []

    cleaned_sections = [_clean_section(section) for section in raw_sections]
    cleaned_sections = [section for section in cleaned_sections if section and section.lower() != "not available"]
    return cleaned_sections[:8]


def normalize_law_key(value):
    """Normalize law labels so multiple text variants map to one lookup key."""
    text = safe_metadata(value, "")
    if not text:
        return ""

    text = text.replace(".", "")
    text = re.sub(r"\s+", " ", text).strip(" ,;")
    text = re.sub(r"^section\s+", "Section ", text, flags=re.IGNORECASE)
    text = re.sub(r"^sec\s+", "Section ", text, flags=re.IGNORECASE)
    text = re.sub(r"^article\s+", "Article ", text, flags=re.IGNORECASE)
    text = re.sub(r"^art\s+", "Article ", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+of\s+the\s+", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+of\s+", " ", text, flags=re.IGNORECASE)
    return text.lower()


def build_law_lookup_candidates(section):
    """Generate likely lookup keys for a law section."""
    normalized = normalize_law_key(section)
    if not normalized:
        return []

    candidates = [normalized]
    stripped_subclause = re.sub(r"\(\d+[a-z]?\)", "", normalized).strip()
    stripped_subclause = re.sub(r"\s+", " ", stripped_subclause)
    if stripped_subclause and stripped_subclause not in candidates:
        candidates.append(stripped_subclause)

    article_match = re.match(r"^(article\s+[a-z0-9\-\/()]+)", normalized)
    if article_match:
        base_article = article_match.group(1)
        if base_article not in candidates:
            candidates.append(base_article)

    section_match = re.match(r"^(section\s+[a-z0-9\-\/()]+(?:\s+[a-z]+)?)", normalized)
    if section_match:
        base_section = section_match.group(1)
        if base_section not in candidates:
            candidates.append(base_section)

    return candidates


@st.cache_resource
def get_auth_store():
    """Create one lightweight local auth store for the app."""
    return AuthStore(USERS_DB_PATH)


@st.cache_data
def load_law_sections_library():
    """Load local law descriptions from a small JSON lookup file."""
    if not LAW_SECTIONS_PATH.exists():
        return {}

    with open(LAW_SECTIONS_PATH, "r", encoding="utf-8") as handle:
        raw_data = json.load(handle)

    normalized_data = {}
    for label, details in raw_data.items():
        key = normalize_law_key(label)
        if not key:
            continue
        normalized_data[key] = {
            "label": safe_metadata(label, ""),
            "title": safe_metadata(details.get("title"), safe_metadata(label)),
            "act": safe_metadata(details.get("act"), ""),
            "description": safe_metadata(details.get("description")),
        }
    return normalized_data


def infer_law_section_details(section):
    """Provide a readable fallback when a law is not yet in the local library."""
    normalized = normalize_law_key(section)
    act = ""
    description = (
        "A saved plain-English note for this law section is not available yet. "
        "You can expand the local lookup file to add a case-specific description."
    )

    act_patterns = [
        ("constitution", "Constitution of India", "This constitutional provision is generally used to test rights, powers, remedies, or limits on state action."),
        ("ipc", "Indian Penal Code", "This penal provision usually defines an offence, punishment, or a rule of criminal liability."),
        ("crpc", "Code of Criminal Procedure", "This procedural provision usually governs investigation, bail, trial steps, or powers of criminal courts."),
        ("cpc", "Code of Civil Procedure", "This procedural provision usually governs civil court jurisdiction, pleadings, or trial process."),
        ("contract act", "Indian Contract Act, 1872", "This provision usually deals with formation of contracts, breach, damages, or contractual remedies."),
        ("negotiable instruments act", "Negotiable Instruments Act, 1881", "This provision usually deals with cheques, negotiable instruments, and related liabilities."),
    ]

    for token, act_name, act_description in act_patterns:
        if token in normalized:
            act = act_name
            description = act_description
            break

    if normalized.startswith("article "):
        if not act:
            act = "Constitution of India"
        if "constitutional provision" not in description.lower():
            description = "This constitutional provision is generally used to define rights, remedies, state powers, or constitutional limitations."
    elif normalized.startswith("section ") and not act:
        act = "Statutory provision"

    return {
        "label": safe_metadata(section),
        "title": safe_metadata(section),
        "act": act,
        "description": description,
        "is_fallback": True,
    }


def get_law_section_details(section, law_library):
    """Resolve law details from the lookup library with a safe fallback."""
    for candidate in build_law_lookup_candidates(section):
        if candidate in law_library:
            details = dict(law_library[candidate])
            details["is_fallback"] = False
            return details
    return infer_law_section_details(section)


def render_clickable_law_sections(sections, law_library, show_scores=False):
    """Render law sections as clickable expanders with descriptions."""
    if not sections:
        st.write("Not available")
        return

    st.caption("Click a law section to view its short description.")
    for item in sections:
        if show_scores:
            section, score = item
            label = f"{safe_metadata(section)} ({float(score):.3f})"
        else:
            section = item
            label = safe_metadata(section)

        details = get_law_section_details(section, law_library)
        with st.expander(label):
            st.write(f"**Title:** {safe_metadata(details.get('title'), label)}")
            act_name = safe_metadata(details.get("act"), "")
            if act_name:
                st.write(f"**Act:** {act_name}")
            st.write(safe_metadata(details.get("description")))
            if details.get("is_fallback"):
                st.caption("Fallback description shown. Add a richer note in config/law_sections.json if needed.")


def initialize_session_state():
    """Set default session keys used by auth and search."""
    st.session_state.setdefault("is_authenticated", False)
    st.session_state.setdefault("current_user", None)


def clear_search_session():
    """Clear auth-protected state on logout."""
    for key in [
        "is_authenticated",
        "current_user",
        "last_results",
        "last_trace",
        "last_query_info",
        "query_input",
    ]:
        st.session_state.pop(key, None)


def render_auth_landing():
    """Show a redesigned login and signup landing page."""
    auth_store = get_auth_store()

    left_col, right_col = st.columns([1.15, 0.85], gap="large")

    with left_col:
        st.markdown(
            """
            <div class="auth-hero">
                <div class="hero-eyebrow">LegalMind Workspace</div>
                <h1>Research precedents with calm, clarity, and courtroom gravity.</h1>
                <p class="hero-copy">
                    A modern legal interface for case discovery, statutory guidance, and explainable ranking.
                    Minimal on noise, strong on legal context.
                </p>
                <div class="hero-tag-row">
                    <span class="hero-tag">Scenario-based search</span>
                    <span class="hero-tag">Law-section intelligence</span>
                    <span class="hero-tag">Explainable results</span>
                </div>
                <div class="auth-points">
                    <div class="auth-point">
                        <strong>Elegant first impression</strong>
                        <span>Designed to feel like a premium legal research desk rather than a default dashboard.</span>
                    </div>
                    <div class="auth-point">
                        <strong>Structured legal reasoning</strong>
                        <span>Cases, sections, citations, and explanations stay visible in one coherent flow.</span>
                    </div>
                    <div class="auth-point">
                        <strong>Lightweight by design</strong>
                        <span>Accounts are stored locally using a small SQLite file, so setup stays simple.</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right_col:
        render_section_header(
            "Secure Access",
            "Enter the legal research workspace",
            "Login if you already have an account, or create one in a few seconds.",
        )

        login_tab, signup_tab = st.tabs(["Login", "Sign Up"])

        with login_tab:
            with st.form("login_form"):
                username = st.text_input("Username", key="login_username")
                password = st.text_input("Password", type="password", key="login_password")
                submitted = st.form_submit_button("Enter Workspace", use_container_width=True)

            if submitted:
                success, message, user = auth_store.authenticate_user(username, password)
                if success:
                    st.session_state["is_authenticated"] = True
                    st.session_state["current_user"] = user
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

        with signup_tab:
            with st.form("signup_form"):
                full_name = st.text_input("Full Name (Optional)", key="signup_full_name")
                username = st.text_input("Username", key="signup_username")
                password = st.text_input("Password", type="password", key="signup_password")
                confirm_password = st.text_input("Confirm Password", type="password", key="signup_confirm_password")
                submitted = st.form_submit_button("Create Account", use_container_width=True)

            if submitted:
                if password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    success, message, user = auth_store.create_user(username, password, full_name)
                    if success:
                        st.session_state["is_authenticated"] = True
                        st.session_state["current_user"] = user
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)


def render_reasoning_section(title, items):
    """Render supporting or opposing observations."""
    st.subheader(title)
    if items:
        for item in items[:3]:
            st.write(f"- {safe_metadata(item)}")
    else:
        st.write("Not available")


def render_sidebar(query_info, trace, display_user, filter_years, filter_topics, filter_decisions):
    """Render the modernized sidebar and return filter widget values."""
    with st.sidebar:
        st.markdown('<div class="sidebar-kicker">LegalMind</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="sidebar-title">{escape(display_user)}</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="sidebar-copy">Refine the retrieval space, upload supporting PDFs, and keep a live view of the current search session.</div>',
            unsafe_allow_html=True,
        )

        if st.button("Logout", use_container_width=True):
            clear_search_session()
            st.rerun()

        st.markdown("---")
        st.subheader("Refine Search")
        year_filter = st.selectbox("Year", options=filter_years, index=0)
        topic_filter = st.selectbox("Legal Topic", options=filter_topics, index=0)
        decision_filter = st.selectbox("Decision Outcome", options=filter_decisions, index=0)
        top_k = st.slider("Results", min_value=5, max_value=25, value=10)
        uploaded_pdf = st.file_uploader("Upload Petition or Judgment PDF", type=["pdf"])

        st.markdown("---")
        st.markdown(
            """
            <div class="mini-panel">
                <div class="sidebar-kicker">Method</div>
                <h3>Hybrid legal retrieval</h3>
                <p>BM25, TF-IDF, PCA, citation graph reranking, and explainability are all still active under the new interface.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if query_info and trace:
            st.markdown("---")
            st.subheader("Live Session")
            st.metric("Language", safe_metadata(query_info.get("detected_language", "en"), "en").upper())
            st.metric("Candidates", trace.get("retrieval", {}).get("candidate_pool_size", 0))
            if trace.get("final", {}).get("top_case_id"):
                st.metric("Top Match", safe_metadata(trace.get("final", {}).get("top_case_id")))
                st.metric("Final Score", f"{safe_float(trace.get('final', {}).get('top_final_score', 0.0)):.3f}")
            st.caption(clip_text(query_info.get("processed_query_en", ""), max_len=130, default="No active query"))

    return year_filter, topic_filter, decision_filter, top_k, uploaded_pdf


def render_workspace_hero(display_user, results, query_info):
    """Render the main branded hero for the workspace."""
    if query_info:
        active_query = clip_text(query_info.get("processed_query_en", ""), max_len=130, default="No active search yet.")
    else:
        active_query = "No active search yet."
    top_case = safe_metadata(results[0].get("case_id"), "Awaiting first search") if results else "Awaiting first search"

    st.markdown(
        f"""
        <div class="hero-shell">
            <div class="hero-grid">
                <div>
                    <div class="hero-eyebrow">Legal Research Dashboard</div>
                    <div class="hero-title">Find precedent with a calmer, sharper legal interface.</div>
                    <div class="hero-copy">
                        Welcome back, {escape(display_user)}. Search by factual narrative, attach a petition or judgment,
                        and move from relevant cases to statutory anchors without losing the legal thread.
                    </div>
                    <div class="hero-tag-row">
                        <span class="hero-tag">Minimal visual noise</span>
                        <span class="hero-tag">Law-aware ranking</span>
                        <span class="hero-tag">Explainable matches</span>
                    </div>
                </div>
                <div class="hero-side-card">
                    <div class="hero-eyebrow" style="color: rgba(232,215,179,0.72);">Current Session</div>
                    <h3>{escape(top_case)}</h3>
                    <p>{escape(active_query)}</p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_search_composer(uploaded_pdf):
    """Render the search area helper content around the query box."""
    left_col, right_col = st.columns([1.38, 0.82], gap="large")

    with left_col:
        render_section_header(
            "Matter Intake",
            "Describe the dispute, legal issue, or factual posture",
            "The engine can work from a typed scenario, an uploaded PDF, or both together.",
        )

    with right_col:
        st.markdown(
            """
            <div class="surface-card search-callout">
                <div class="section-eyebrow">Why this feels different</div>
                <div class="section-copy">
                    The interface is intentionally restrained: fewer distractions, better hierarchy,
                    and a visual tone that still feels legal, credible, and presentation-ready.
                </div>
                <div class="hero-tag-row">
                    <span class="mini-chip">Case summaries</span>
                    <span class="mini-chip">Law descriptions</span>
                    <span class="mini-chip">Ranking trace</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if uploaded_pdf is not None:
            st.caption(f"PDF attached: {safe_metadata(uploaded_pdf.name)}")


def render_empty_state():
    """Render the redesigned empty state before the first search."""
    st.markdown(
        """
        <div class="empty-shell">
            <div class="section-eyebrow">Ready To Search</div>
            <h3 class="section-title">Your legal workspace is prepared.</h3>
            <div class="section-copy">
                Start with a factual scenario, mention a section if you know it, or upload a petition to ground the retrieval.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_feature_cards(
        [
            {
                "title": "Narrative-first retrieval",
                "description": "Search the way a lawyer thinks through facts, claims, and relief, not just by keywords.",
            },
            {
                "title": "Section-aware guidance",
                "description": "Open law sections directly inside results to understand why they matter in the case context.",
            },
            {
                "title": "Explainable ranking",
                "description": "Keep the model trace visible so the final match feels reasoned, not opaque.",
            },
        ]
    )


def render_results_overview(results, trace, query_info):
    """Render summary cards for the current result set."""
    trace = trace or {}
    query_info = query_info or {}
    final_trace = trace.get("final", {})
    retrieval = trace.get("retrieval", {})
    top_result = results[0] if results else {}

    render_stat_cards(
        [
            {
                "label": "Top Match",
                "value": safe_metadata(top_result.get("case_id"), "No match"),
                "note": clip_text(top_result.get("legal_topic", ""), max_len=70, default="No active topic"),
            },
            {
                "label": "Final Score",
                "value": f"{safe_float(top_result.get('final_score', 0.0)):.3f}",
                "note": final_trace.get("score_formula", "Hybrid retrieval score"),
            },
            {
                "label": "Candidate Pool",
                "value": str(retrieval.get("candidate_pool_size", 0)),
                "note": f"Language: {safe_metadata(query_info.get('detected_language', 'en'), 'en').upper()}",
            },
            {
                "label": "Recommended Laws",
                "value": str(len(top_result.get("recommended_law_sections", []))),
                "note": "Top statutory anchors extracted from ranked results.",
            },
        ]
    )


def render_reasoning_panels(results):
    """Render supporting and opposing reasoning in two clean columns."""
    top_result = results[0] if results else {}
    supporting = top_result.get("supporting_reasoning", [])
    opposing = top_result.get("opposing_reasoning", [])

    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        render_html_list_card("Supporting Observations", items=supporting, empty_message="No supporting observations available.")
    with col_b:
        render_html_list_card("Opposing Observations", items=opposing, empty_message="No opposing observations available.")


def render_distribution_charts(results_df):
    """Render law and outcome distribution charts."""
    render_section_header(
        "Pattern View",
        "How the result set clusters",
        "A quick visual read of which law sections recur and how outcomes trend across the retrieved cases.",
    )

    law_counts = {}
    if "law_sections" in results_df.columns:
        for sections in results_df["law_sections"]:
            values = sections if isinstance(sections, list) else format_law_sections(sections)
            for section in values:
                label = safe_metadata(section, "")
                if label:
                    law_counts[label] = law_counts.get(label, 0) + 1

    outcome_counts = {"Allowed": 0, "Dismissed": 0}
    if "decision_outcome" in results_df.columns:
        for outcome in results_df["decision_outcome"]:
            normalized = safe_metadata(outcome, "").lower()
            if any(word in normalized for word in ["allowed", "granted", "upheld", "accepted", "permitted"]):
                outcome_counts["Allowed"] += 1
            elif any(word in normalized for word in ["dismissed", "rejected", "denied", "refused", "disposed"]):
                outcome_counts["Dismissed"] += 1

    chart_left, chart_right = st.columns(2, gap="large")

    with chart_left:
        if law_counts:
            law_df = pd.DataFrame(
                [
                    {"Law Section": law, "Frequency": count}
                    for law, count in sorted(law_counts.items(), key=lambda item: item[1], reverse=True)[:10]
                ]
            )
            law_fig = px.bar(
                law_df,
                x="Law Section",
                y="Frequency",
                title="Law Section Distribution",
            )
            law_fig.update_layout(xaxis_tickangle=-28)
            st.plotly_chart(style_plot(law_fig, accent=COLOR_GOLD), width="stretch")
        else:
            render_html_list_card("Law Section Distribution", paragraph="Law section distribution is not available for this search.")

    with chart_right:
        outcome_df = pd.DataFrame(
            [{"Outcome": label, "Count": count} for label, count in outcome_counts.items()]
        )
        outcome_fig = px.bar(
            outcome_df,
            x="Outcome",
            y="Count",
            title="Outcome Distribution",
        )
        st.plotly_chart(style_plot(outcome_fig, accent=COLOR_NAVY), width="stretch")


def render_result_card(result, law_library, rank):
    """Render a redesigned result card with tabs."""
    case_id = safe_metadata(result.get("case_id"))
    topic = safe_metadata(result.get("legal_topic"))
    year = safe_metadata(result.get("judgment_year"))
    outcome = safe_metadata(result.get("decision_outcome"))
    outcome_class = outcome_tone(outcome)
    summary = clip_text(result.get("case_summary"), max_len=520)
    issues = extract_issue_items(result.get("key_issues"))
    sections = format_law_sections(result.get("law_sections", []))
    features = result.get("explainability_features", [])
    citation_path = result.get("citation_path_from_seed", [])

    st.markdown(
        f"""
        <div class="case-shell">
            <div class="case-topline">Case File {rank:02d}</div>
            <div class="case-title-row">
                <div>
                    <h3 class="case-title">{escape(case_id)}</h3>
                    <p class="case-subtitle">{escape(topic)} - {escape(year)}</p>
                </div>
                <div class="case-chip-row">
                    <span class="case-chip {outcome_class}">{escape(outcome)}</span>
                    <span class="case-chip">Similarity {safe_float(result.get('similarity_score', 0.0)):.1%}</span>
                    <span class="case-chip">Final {safe_float(result.get('final_score', 0.0)):.3f}</span>
                </div>
            </div>
            <div class="case-divider"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_stat_cards(
        [
            {
                "label": "Hybrid",
                "value": f"{safe_float(result.get('hybrid_similarity', 0.0)):.3f}",
                "note": "Combined cosine and BM25 signal.",
            },
            {
                "label": "Cosine",
                "value": f"{safe_float(result.get('cosine_similarity', 0.0)):.3f}",
                "note": "Semantic vector similarity.",
            },
            {
                "label": "BM25",
                "value": f"{safe_float(result.get('bm25_score', 0.0)):.3f}",
                "note": "Lexical retrieval contribution.",
            },
            {
                "label": "Citation Bonus",
                "value": f"{safe_float(result.get('citation_graph_bonus', 0.0)):.3f}",
                "note": "Authority and graph connection lift.",
            },
        ]
    )

    overview_tab, legal_tab, reasoning_tab, judgment_tab = st.tabs(
        ["Overview", "Law & Outcome", "Why It Matched", "Judgment Text"]
    )

    with overview_tab:
        col_a, col_b = st.columns([1.18, 0.82], gap="large")
        with col_a:
            render_html_list_card("Case Summary", paragraph=summary)
        with col_b:
            render_html_list_card("Key Issues", items=issues, empty_message="No structured issue list available.")

        text_length = safe_metadata(result.get("text_length"), "")
        if text_length:
            try:
                text_length = f"{int(float(text_length)):,} chars"
            except (ValueError, TypeError):
                text_length = safe_metadata(text_length)

        citation_count = safe_metadata(result.get("citation_count"), "")
        if citation_count:
            try:
                citation_count = str(int(float(citation_count)))
            except (ValueError, TypeError):
                citation_count = safe_metadata(citation_count)

        meta_cols = st.columns(4)
        meta_items = [
            ("Topic", topic),
            ("Year", year),
            ("Length", safe_metadata(text_length)),
            ("Citations", safe_metadata(citation_count)),
        ]
        for column, (label, value) in zip(meta_cols, meta_items):
            with column:
                render_html_list_card(label, paragraph=safe_metadata(value))

    with legal_tab:
        col_a, col_b = st.columns([1, 1], gap="large")
        with col_a:
            render_section_header(
                "Statutory Context",
                "Law sections surfaced for this case",
                "Each section opens into a short description so the legal relevance is easier to read.",
            )
            render_clickable_law_sections(sections, law_library)
        with col_b:
            match_snapshot = [
                f"Law overlap score: {safe_float(result.get('law_overlap', 0.0)):.0f}",
                f"Authority score: {safe_float(result.get('citation_graph_authority', 0.0)):.3f}",
                f"In-degree: {int(safe_float(result.get('citation_graph_in_degree', 0.0)))}",
            ]
            if "ml_reranker_score" in result:
                match_snapshot.append(f"ML reranker score: {safe_float(result.get('ml_reranker_score', 0.0)):.3f}")
            render_html_list_card("Decision Outcome", paragraph=outcome)
            render_html_list_card(
                "Match Snapshot",
                items=match_snapshot,
            )

    with reasoning_tab:
        col_a, col_b = st.columns([1, 1], gap="large")
        with col_a:
            render_html_list_card("Explanation", paragraph=clip_text(result.get("explanation"), max_len=520))
            render_html_list_card("Why This Case Is Relevant", paragraph=clip_text(result.get("why_relevant"), max_len=520))
        with col_b:
            matched_features = [
                f"{safe_metadata(item.get('term'))} ({safe_float(item.get('weight', 0.0)):.3f})"
                for item in features[:5]
                if safe_metadata(item.get("term"), "") != ""
            ]
            render_html_list_card(
                f"Explainability Method: {safe_metadata(result.get('explainability_method'))}",
                items=matched_features,
                empty_message="No matched features available.",
            )
            render_html_list_card(
                "Citation Path From Seed",
                paragraph=" -> ".join(citation_path) if citation_path else None,
                empty_message="No citation path available.",
            )

    with judgment_tab:
        full_text = safe_metadata(result.get("full_text"), "")
        if full_text:
            st.write(full_text[:50000] + ("..." if len(full_text) > 50000 else ""))
        else:
            st.info("Full judgment text is not available for this result.")

    st.markdown("<div style='height: 1.1rem;'></div>", unsafe_allow_html=True)


def summarize_list(items, limit=6, default="Not available"):
    """Return a compact comma-separated preview."""
    if not items:
        return default

    preview = []
    for item in items[:limit]:
        cleaned = safe_metadata(item, "")
        if cleaned:
            preview.append(cleaned)

    return ", ".join(preview) if preview else default


def clip_text(value, max_len=420, default="Not available"):
    """Return a shortened text preview."""
    text = safe_metadata(value, default)
    if text == default:
        return default
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= max_len:
        return text
    return text[: max_len - 3].rstrip() + "..."


def extract_issue_items(value, max_items=4):
    """Convert issue text into clean bullet items."""
    text = safe_metadata(value)
    if text == "Not available":
        return []

    items = []
    for issue in re.split(r"[.;\n]", text):
        cleaned = re.sub(r"\s+", " ", issue).strip(" -")
        if cleaned and len(cleaned) > 10 and cleaned not in items:
            items.append(cleaned[:220])
        if len(items) >= max_items:
            break
    return items


def outcome_tone(outcome):
    """Pick a visual tone based on decision wording."""
    text = safe_metadata(outcome, "").lower()
    if any(word in text for word in ["allowed", "granted", "upheld", "accepted", "permitted"]):
        return "success"
    if any(word in text for word in ["dismissed", "rejected", "denied", "refused", "disposed"]):
        return "danger"
    return "neutral"


def style_plot(fig, accent=COLOR_GOLD):
    """Apply a consistent dashboard style to plotly figures."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": COLOR_INK, "family": "Georgia"},
        title_font={"size": 18, "color": COLOR_INK},
        margin={"l": 10, "r": 10, "t": 48, "b": 12},
    )
    fig.update_xaxes(showgrid=False, linecolor="rgba(18,32,51,0.12)", tickfont={"color": COLOR_MUTED})
    fig.update_yaxes(gridcolor="rgba(18,32,51,0.08)", zeroline=False, tickfont={"color": COLOR_MUTED})
    fig.update_traces(marker_color=accent)
    return fig


def inject_global_styles():
    """Inject a premium legal dashboard style."""
    st.markdown(
        f"""
        <style>
        :root {{
            --ink: {COLOR_INK};
            --muted: {COLOR_MUTED};
            --gold: {COLOR_GOLD};
            --gold-soft: {COLOR_GOLD_SOFT};
            --navy: {COLOR_NAVY};
            --paper: {COLOR_PAPER};
            --panel: {COLOR_PANEL};
            --panel-strong: {COLOR_PANEL_STRONG};
            --border: {COLOR_BORDER};
        }}
        .stApp {{
            background:
                radial-gradient(circle at 8% 8%, rgba(183, 138, 67, 0.18), transparent 24%),
                radial-gradient(circle at 92% 12%, rgba(24, 38, 60, 0.08), transparent 28%),
                linear-gradient(180deg, #fbf7f0 0%, #f3eee5 48%, #f6f2ea 100%);
            color: var(--ink);
        }}
        [data-testid="stHeader"] {{ background: rgba(0, 0, 0, 0); }}
        .block-container {{ max-width: 1220px; padding-top: 1.25rem; padding-bottom: 3rem; }}
        [data-testid="stSidebar"] {{
            background:
                radial-gradient(circle at top, rgba(183, 138, 67, 0.2), transparent 32%),
                linear-gradient(180deg, #18263c 0%, #111d2f 100%);
            border-right: 1px solid rgba(232, 215, 179, 0.12);
        }}
        [data-testid="stSidebar"] * {{ color: #f8f4ed; }}
        h1, h2, h3 {{ font-family: Georgia, "Times New Roman", serif; color: var(--ink); letter-spacing: -0.02em; }}
        p, li, label, span, div {{ font-family: "Segoe UI", "Trebuchet MS", sans-serif; }}
        .hero-shell, .surface-card, .empty-shell, .auth-hero {{
            background: linear-gradient(180deg, rgba(255,255,255,0.92) 0%, rgba(255,255,255,0.74) 100%);
            border: 1px solid var(--border);
            border-radius: 28px;
            box-shadow: 0 18px 50px rgba(17, 29, 47, 0.08);
        }}
        .hero-shell {{ padding: 2rem 2rem 1.8rem 2rem; overflow: hidden; position: relative; }}
        .hero-shell::after {{
            content: "";
            position: absolute;
            inset: auto -10% -25% 55%;
            height: 240px;
            background: radial-gradient(circle, rgba(183,138,67,0.26) 0%, rgba(183,138,67,0) 68%);
            pointer-events: none;
        }}
        .hero-eyebrow, .section-eyebrow {{
            text-transform: uppercase;
            letter-spacing: 0.18em;
            font-size: 0.74rem;
            color: var(--gold);
            font-weight: 700;
        }}
        .hero-title {{ font-size: clamp(2.2rem, 5vw, 4rem); line-height: 1.05; margin: 0.45rem 0 0.8rem 0; max-width: 11ch; }}
        .hero-copy, .section-copy {{ color: var(--muted); font-size: 1.02rem; line-height: 1.7; max-width: 62ch; }}
        .hero-grid {{ display: grid; grid-template-columns: 1.45fr 0.95fr; gap: 1.2rem; align-items: end; }}
        .hero-tag-row {{ display: flex; flex-wrap: wrap; gap: 0.65rem; margin-top: 1rem; }}
        .hero-tag, .mini-chip {{
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            padding: 0.52rem 0.9rem;
            border-radius: 999px;
            background: rgba(24, 38, 60, 0.06);
            border: 1px solid rgba(24, 38, 60, 0.08);
            color: var(--ink);
            font-size: 0.88rem;
            font-weight: 600;
        }}
        .hero-side-card, .mini-panel {{
            background: linear-gradient(180deg, rgba(24,38,60,0.97) 0%, rgba(31,48,74,0.95) 100%);
            color: #f5efe4;
            border-radius: 24px;
            padding: 1.2rem 1.25rem;
            border: 1px solid rgba(232,215,179,0.18);
        }}
        .hero-side-card h3, .mini-panel h3 {{ color: #f8f4ed; margin: 0.35rem 0 0.55rem 0; font-size: 1.25rem; }}
        .hero-side-card p, .mini-panel p {{ color: rgba(248,244,237,0.8); margin: 0; line-height: 1.7; }}
        .section-head {{ margin: 0.1rem 0 1.1rem 0; }}
        .section-title {{ margin: 0.28rem 0 0.35rem 0; font-size: 1.7rem; }}
        .surface-card, .empty-shell {{ padding: 1.25rem 1.3rem; }}
        .search-callout {{ display: grid; gap: 0.9rem; }}
        .feature-card, .stat-card, .list-card {{
            background: rgba(255,255,255,0.65);
            border: 1px solid var(--border);
            border-radius: 22px;
            padding: 1rem 1.05rem;
            height: 100%;
        }}
        .feature-card h4, .list-card h4 {{
            margin: 0 0 0.35rem 0;
            font-family: Georgia, "Times New Roman", serif;
            color: var(--ink);
            font-size: 1.08rem;
        }}
        .feature-card p, .list-card p, .list-card li {{
            color: var(--muted);
            margin: 0;
            line-height: 1.6;
            font-size: 0.95rem;
        }}
        .stat-label {{
            display: block; color: var(--muted); font-size: 0.8rem; text-transform: uppercase;
            letter-spacing: 0.12em; margin-bottom: 0.45rem;
        }}
        .stat-value {{ display: block; color: var(--ink); font-family: Georgia, "Times New Roman", serif; font-size: 1.55rem; margin-bottom: 0.4rem; }}
        .stat-note {{ color: var(--muted); font-size: 0.92rem; line-height: 1.5; }}
        .case-shell {{
            background: linear-gradient(180deg, rgba(255,255,255,0.94) 0%, rgba(255,255,255,0.76) 100%);
            border: 1px solid var(--border);
            border-radius: 28px;
            padding: 1.45rem 1.45rem 1.15rem 1.45rem;
            box-shadow: 0 18px 45px rgba(17, 29, 47, 0.08);
        }}
        .case-topline {{ color: var(--gold); text-transform: uppercase; letter-spacing: 0.16em; font-size: 0.74rem; font-weight: 700; margin-bottom: 0.55rem; }}
        .case-title-row {{ display: flex; justify-content: space-between; gap: 1rem; align-items: flex-start; margin-bottom: 0.7rem; }}
        .case-title {{ margin: 0; font-size: 1.5rem; line-height: 1.15; }}
        .case-subtitle {{ margin: 0.25rem 0 0 0; color: var(--muted); font-size: 0.98rem; }}
        .case-chip-row {{ display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 0.55rem; }}
        .case-chip {{
            padding: 0.48rem 0.78rem; border-radius: 999px; border: 1px solid rgba(24,38,60,0.1);
            background: rgba(24,38,60,0.06); color: var(--ink); font-size: 0.84rem; font-weight: 700; white-space: nowrap;
        }}
        .tone-success {{ background: rgba(31, 122, 87, 0.12); color: #1f5d48; border-color: rgba(31, 122, 87, 0.18); }}
        .tone-danger {{ background: rgba(150, 63, 49, 0.12); color: #7d3a2f; border-color: rgba(150, 63, 49, 0.18); }}
        .tone-neutral {{ background: rgba(24, 38, 60, 0.06); color: var(--ink); border-color: rgba(24, 38, 60, 0.1); }}
        .case-divider {{ height: 1px; background: linear-gradient(90deg, rgba(18,32,51,0.12), rgba(18,32,51,0)); margin: 0.9rem 0 1rem 0; }}
        .list-card ul {{ padding-left: 1.15rem; margin: 0.2rem 0 0 0; }}
        .empty-shell {{ min-height: 220px; }}
        .auth-hero {{ padding: 2rem; min-height: 480px; }}
        .auth-hero h1 {{ font-size: clamp(2.2rem, 5vw, 3.8rem); line-height: 1.06; margin: 0.45rem 0 0.8rem 0; max-width: 10ch; }}
        .auth-points {{ margin-top: 1.25rem; display: grid; gap: 0.8rem; }}
        .auth-point {{ background: rgba(24,38,60,0.04); border: 1px solid rgba(24,38,60,0.08); border-radius: 18px; padding: 0.9rem 1rem; }}
        .auth-point strong {{ display: block; color: var(--ink); margin-bottom: 0.18rem; font-family: Georgia, "Times New Roman", serif; }}
        .auth-point span {{ color: var(--muted); line-height: 1.6; font-size: 0.95rem; }}
        .sidebar-kicker {{ color: rgba(248,244,237,0.72); text-transform: uppercase; letter-spacing: 0.18em; font-size: 0.72rem; font-weight: 700; }}
        .sidebar-title {{ color: #f8f4ed; font-family: Georgia, "Times New Roman", serif; font-size: 1.3rem; margin: 0.25rem 0 0.35rem 0; }}
        .sidebar-copy {{ color: rgba(248,244,237,0.76); font-size: 0.92rem; line-height: 1.65; }}
        .stButton > button, .stFormSubmitButton > button {{
            height: 3rem; border-radius: 999px; border: 1px solid rgba(183,138,67,0.32);
            background: linear-gradient(135deg, #18263c 0%, #21324b 100%); color: #f8f4ed;
            font-weight: 700; letter-spacing: 0.02em; box-shadow: 0 10px 24px rgba(24,38,60,0.18);
        }}
        .stButton > button:hover, .stFormSubmitButton > button:hover {{ border-color: rgba(183,138,67,0.55); color: #fffaf2; }}
        .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div, .stSlider {{ border-radius: 20px !important; }}
        .stTextInput input, .stTextArea textarea {{
            background: rgba(255,255,255,0.92) !important; border: 1px solid rgba(18,32,51,0.1) !important;
            color: var(--ink) !important; box-shadow: inset 0 1px 0 rgba(255,255,255,0.45);
        }}
        .stTextArea textarea {{ min-height: 180px; line-height: 1.65; }}
        div[data-baseweb="tab-list"] {{ gap: 0.6rem; flex-wrap: wrap; }}
        button[role="tab"] {{
            border-radius: 999px !important; padding: 0.55rem 1rem !important; border: 1px solid rgba(18,32,51,0.08) !important;
            background: rgba(255,255,255,0.55) !important; color: var(--muted) !important; font-weight: 700 !important;
        }}
        button[role="tab"][aria-selected="true"] {{
            background: linear-gradient(135deg, rgba(24,38,60,0.95), rgba(33,50,75,0.95)) !important;
            color: #f8f4ed !important; border-color: rgba(183,138,67,0.26) !important;
        }}
        div[data-testid="stMetric"] {{ background: rgba(255,255,255,0.72); border: 1px solid var(--border); border-radius: 22px; padding: 0.85rem 1rem; }}
        div[data-testid="stMetricLabel"] {{ color: var(--muted); text-transform: uppercase; letter-spacing: 0.12em; }}
        div[data-testid="stMetricValue"] {{ color: var(--ink); font-family: Georgia, "Times New Roman", serif; }}
        .streamlit-expanderHeader {{
            border-radius: 18px; background: rgba(255,255,255,0.6); border: 1px solid rgba(18,32,51,0.08);
            color: var(--ink); font-weight: 700;
        }}
        details {{ background: rgba(255,255,255,0.55); border: 1px solid rgba(18,32,51,0.08); border-radius: 20px; padding: 0.15rem 0.3rem; }}
        .stAlert {{ border-radius: 20px; border: 1px solid rgba(18,32,51,0.08); }}
        @media (max-width: 900px) {{
            .hero-grid {{ grid-template-columns: 1fr; }}
            .case-title-row {{ flex-direction: column; }}
            .case-chip-row {{ justify-content: flex-start; }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(eyebrow, title, subtitle=""):
    """Render a styled section header."""
    st.markdown(
        f"""
        <div class="section-head">
            <div class="section-eyebrow">{escape(eyebrow)}</div>
            <h2 class="section-title">{escape(title)}</h2>
            <div class="section-copy">{escape(subtitle)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_cards(items):
    """Render a row of stylized summary cards."""
    columns = st.columns(len(items))
    for column, item in zip(columns, items):
        with column:
            st.markdown(
                f"""
                <div class="stat-card">
                    <span class="stat-label">{escape(item['label'])}</span>
                    <span class="stat-value">{escape(item['value'])}</span>
                    <div class="stat-note">{escape(item['note'])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_feature_cards(items):
    """Render feature cards for empty and landing states."""
    columns = st.columns(len(items))
    for column, item in zip(columns, items):
        with column:
            st.markdown(
                f"""
                <div class="feature-card">
                    <h4>{escape(item['title'])}</h4>
                    <p>{escape(item['description'])}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_html_list_card(title, items=None, paragraph=None, empty_message="Not available"):
    """Render a compact content card."""
    if items:
        body = "<ul>" + "".join(f"<li>{escape(item)}</li>" for item in items) + "</ul>"
    elif paragraph:
        body = f"<p>{escape(paragraph)}</p>"
    else:
        body = f"<p>{escape(empty_message)}</p>"

    st.markdown(
        f"""
        <div class="list-card">
            <h4>{escape(title)}</h4>
            {body}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_pipeline_sidebar(query_info, trace, results):
    """Keep a compact pipeline summary in the sidebar while scrolling."""
    with st.sidebar:
        st.markdown("---")
        st.subheader("Live Algorithm Output")
        st.caption("Compact summary for judge demo while you scroll.")

        detected_language = safe_metadata(query_info.get("detected_language", "en"), "en").upper()
        processed_query = safe_metadata(query_info.get("processed_query_en", ""))
        top_terms = [item.get("term", "") for item in trace.get("tfidf", {}).get("top_terms", []) if item.get("term")]
        final_result = trace.get("final", {})
        retrieval = trace.get("retrieval", {})
        citation_graph = trace.get("citation_graph", {})

        st.write(f"**Language:** {detected_language}")
        st.write(f"**Processed Query:** {processed_query[:120]}{'...' if len(processed_query) > 120 else ''}")
        st.write(f"**Top TF-IDF Terms:** {summarize_list(top_terms, limit=5)}")
        st.write(
            f"**PCA:** {trace.get('pca', {}).get('input_dimensions', 0)} -> "
            f"{trace.get('pca', {}).get('output_dimensions', 0)}"
        )
        st.write(f"**Hybrid Candidates:** {retrieval.get('candidate_pool_size', 0)}")
        st.write(f"**Citation Graph:** {citation_graph.get('nodes', 0)} nodes / {citation_graph.get('edges', 0)} edges")

        if results:
            st.write(f"**Top Match:** {safe_metadata(final_result.get('top_case_id'))}")
            st.write(f"**Final Score:** {float(final_result.get('top_final_score', 0.0)):.3f}")
        else:
            st.write("**Top Match:** No matching cases")


def render_pipeline_dashboard(query_info, trace, results):
    """Render a redesigned and more readable pipeline dashboard."""
    preprocessing = trace.get("preprocessing", {})
    tfidf = trace.get("tfidf", {})
    pca = trace.get("pca", {})
    retrieval = trace.get("retrieval", {})
    citation_graph = trace.get("citation_graph", {})
    final_trace = trace.get("final", {})
    reranker = trace.get("reranker", {})
    top_result = results[0] if results else {}

    render_section_header(
        "Pipeline Trace",
        "Explainable retrieval, organized cleanly",
        "The full ranking logic is still visible, but it is grouped into easier slices for demos and review.",
    )

    metric_cols = st.columns(4)
    with metric_cols[0]:
        st.metric("Detected Language", safe_metadata(query_info.get("detected_language", "en"), "en").upper())
    with metric_cols[1]:
        st.metric("Query Tokens", len(preprocessing.get("query_terms", [])))
    with metric_cols[2]:
        st.metric("TF-IDF Active Terms", tfidf.get("non_zero_terms", 0))
    with metric_cols[3]:
        st.metric("Candidate Matches", retrieval.get("candidate_pool_size", 0))

    tab_a, tab_b, tab_c = st.tabs(["Intake & Preprocessing", "Retrieval & Graph", "Final Reasoning"])

    with tab_a:
        col_a, col_b = st.columns(2, gap="large")
        with col_a:
            render_html_list_card(
                "Original Query",
                paragraph=clip_text(query_info.get("original_query", ""), max_len=1200, default="No query captured."),
            )
            render_html_list_card(
                "Search Query Used By Engine",
                paragraph=clip_text(query_info.get("processed_query_en", ""), max_len=1200, default="No processed query available."),
            )
        with col_b:
            render_html_list_card(
                "Preprocessing Snapshot",
                items=[
                    f"Source mode: {safe_metadata(query_info.get('source_mode'))}",
                    f"Cleaned query: {clip_text(preprocessing.get('cleaned_query', ''), max_len=120)}",
                    f"Tokens: {summarize_list(preprocessing.get('query_terms', []), limit=10)}",
                    f"Law sections found: {summarize_list(preprocessing.get('query_law_sections', []), limit=6)}",
                ],
            )
            if query_info.get("pdf_preview"):
                render_html_list_card(
                    "PDF Preview Added To Query",
                    paragraph=clip_text(query_info.get("pdf_preview", ""), max_len=700),
                )

    with tab_b:
        col_a, col_b = st.columns(2, gap="large")
        with col_a:
            render_html_list_card(
                "Vector And Fusion Summary",
                items=[
                    f"Vector size: {tfidf.get('vector_size', 0):,} features",
                    f"Top TF-IDF terms: {summarize_list([item.get('term', '') for item in tfidf.get('top_terms', [])], limit=6)}",
                    f"PCA status: {'Applied' if pca.get('applied') else 'Skipped'}",
                    f"Dimensions: {pca.get('input_dimensions', 0)} -> {pca.get('output_dimensions', 0)}",
                    f"Fusion weights: Cosine {safe_float(retrieval.get('fusion_weights', {}).get('cosine', 0.0)):.2f} + BM25 {safe_float(retrieval.get('fusion_weights', {}).get('bm25', 0.0)):.2f}",
                ],
            )
            raw_matches_df = pd.DataFrame(retrieval.get("top_hybrid_matches", []))
            if not raw_matches_df.empty:
                st.dataframe(raw_matches_df, width="stretch")
        with col_b:
            render_html_list_card(
                "Citation Graph View",
                items=[
                    f"Graph size: {citation_graph.get('nodes', 0)} nodes / {citation_graph.get('edges', 0)} edges",
                    f"Seed case: {safe_metadata(citation_graph.get('seed_case_id'))}",
                    f"Top authority score: {safe_float(top_result.get('citation_graph_authority', 0.0)):.3f}",
                    f"Graph bonus: {safe_float(top_result.get('citation_graph_bonus', 0.0)):.3f}",
                ],
            )
            dynamic_matches_df = pd.DataFrame(retrieval.get("top_dynamic_matches", []))
            if not dynamic_matches_df.empty:
                st.dataframe(dynamic_matches_df, width="stretch")

    with tab_c:
        col_a, col_b = st.columns([1.15, 0.85], gap="large")
        with col_a:
            render_html_list_card(
                "Why The Top Result Won",
                items=[
                    f"Top case: {safe_metadata(top_result.get('case_id'))}",
                    f"Similarity score: {safe_float(top_result.get('similarity_score', 0.0)):.1%}",
                    f"Final score: {safe_float(top_result.get('final_score', 0.0)):.3f}",
                    f"Why it won: {clip_text(top_result.get('why_relevant', ''), max_len=140)}",
                    f"Explanation: {clip_text(top_result.get('explanation', ''), max_len=140)}",
                ],
            )
            explain_df = pd.DataFrame(final_trace.get("explainability", {}).get("features", []))
            if not explain_df.empty:
                st.dataframe(explain_df, width="stretch")
        with col_b:
            render_html_list_card("Scoring Formula", paragraph=safe_metadata(final_trace.get("score_formula")))
            reranker_items = [
                f"Enabled: {'Yes' if reranker.get('enabled') else 'No'}",
                f"Model loaded: {'Yes' if reranker.get('model_loaded') else 'No'}",
                f"Weight: {safe_float(reranker.get('weight', 0.0)):.2f}",
            ]
            if reranker.get("metrics"):
                metrics = reranker["metrics"]
                if metrics.get("accuracy") is not None:
                    reranker_items.append(f"Accuracy: {metrics['accuracy']:.3f}")
                if metrics.get("f1") is not None:
                    reranker_items.append(f"F1: {metrics['f1']:.3f}")
                if metrics.get("precision") is not None:
                    reranker_items.append(f"Precision: {metrics['precision']:.3f}")
                if metrics.get("recall") is not None:
                    reranker_items.append(f"Recall: {metrics['recall']:.3f}")
                if metrics.get("roc_auc") is not None:
                    reranker_items.append(f"ROC AUC: {metrics['roc_auc']:.3f}")

            render_html_list_card(
                "Learned Reranker",
                items=reranker_items,
            )
            recommended_laws = [
                f"{safe_metadata(item.get('law'))} ({safe_float(item.get('score', 0.0)):.3f})"
                for item in final_trace.get("recommended_law_sections", [])[:5]
            ]
            render_html_list_card(
                "Recommended Law Sections",
                items=recommended_laws,
                empty_message="No recommended law sections available.",
            )
            render_html_list_card(
                "Supporting Reasoning",
                items=final_trace.get("supporting_reasoning", []),
                empty_message="No supporting reasoning available.",
            )


def get_dataset_signature():
    """Return a cache key that changes whenever the dataset file changes."""
    loader = LegalDatasetLoader()
    dataset_path = loader._path
    if not dataset_path.exists():
        return "missing-dataset"
    stat = dataset_path.stat()
    return f"{dataset_path.name}:{stat.st_size}:{int(stat.st_mtime)}"


st.set_page_config(
    page_title="LegalMind",
    page_icon="L",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main():
    inject_global_styles()
    initialize_session_state()
    if not st.session_state.get("is_authenticated"):
        render_auth_landing()
        return

    law_library = load_law_sections_library()
    current_user = st.session_state.get("current_user") or {}
    display_user = safe_metadata(current_user.get("full_name") or current_user.get("username"), "User")

    @st.cache_data
    def get_filter_options():
        loader = LegalDatasetLoader()
        dataset = loader.load()
        years = ["All"] + loader.get_unique_years()
        topics = ["All"] + loader.get_unique_topics()
        decisions = ["All"]
        if "decision_outcome" in dataset.columns:
            values = dataset["decision_outcome"].dropna().astype(str).str.strip().unique().tolist()
            decisions += sorted([value for value in values if value and value.lower() != "nan"])
        return years, topics, decisions

    results = st.session_state.get("last_results", [])
    trace = st.session_state.get("last_trace")
    query_info = st.session_state.get("last_query_info")

    filter_years, filter_topics, filter_decisions = get_filter_options()
    year_filter, topic_filter, decision_filter, top_k, uploaded_pdf = render_sidebar(
        query_info=query_info,
        trace=trace,
        display_user=display_user,
        filter_years=filter_years,
        filter_topics=filter_topics,
        filter_decisions=filter_decisions,
    )

    render_workspace_hero(display_user, results, query_info)
    render_search_composer(uploaded_pdf)

    query = st.text_area(
        "Search Narrative",
        height=180,
        placeholder="Example: Regular bail under Section 439 CrPC after long custody, charge sheet filed, and low chance of witness tampering.",
        key="query_input",
        label_visibility="collapsed",
    )

    action_left, action_right = st.columns([0.24, 0.76])
    with action_left:
        search_clicked = st.button("Run Legal Search", use_container_width=True)
    with action_right:
        if uploaded_pdf is not None:
            st.caption(f"PDF ready for retrieval: {safe_metadata(uploaded_pdf.name)}")
        else:
            st.caption("Optional: upload a petition or judgment from the sidebar to enrich the query.")

    @st.cache_resource
    def get_engine(dataset_signature):
        engine = SearchEngine()
        engine.index()
        return engine

    active_query = query.strip()
    pdf_text = ""
    pdf_extractor = None
    if uploaded_pdf is not None:
        try:
            pdf_text, pdf_extractor = extract_text_from_pdf_bytes(uploaded_pdf.getvalue())
            pdf_text = pdf_text[:6000]
        except ImportError as exc:
            if search_clicked:
                st.error(f"{exc} Add the PDF dependency from requirements before using PDF upload.")
        except Exception as exc:
            if search_clicked:
                st.error(f"Could not read the uploaded PDF: {exc}")

    if pdf_text and active_query:
        active_query = f"{active_query}\n\n{pdf_text}"
    elif pdf_text:
        active_query = pdf_text

    if search_clicked and active_query.strip():
        with st.spinner("Analyzing legal precedents..."):
            time.sleep(0.5)

        from src.core.language import MultilingualPipeline

        lang_pipeline = MultilingualPipeline()
        query_info = lang_pipeline.process_query(active_query.strip())
        query_info["source_mode"] = "pdf+typed" if pdf_text and query.strip() else "pdf" if pdf_text else "typed"
        query_info["pdf_extractor"] = pdf_extractor
        query_info["pdf_preview"] = pdf_text[:500] if pdf_text else ""

        if query_info["detected_language"] != "en":
            st.info(f"Translated from {query_info['detected_language'].upper()}: {query_info['processed_query_en']}")
        if pdf_text:
            st.info(
                f"PDF content added to the query using {safe_metadata(pdf_extractor, 'pdf extractor')}. "
                f"Showing the first {len(pdf_text):,} characters to the retriever."
            )

        engine = get_engine(get_dataset_signature())
        results, trace = engine.search(
            query=query_info["processed_query_en"],
            top_k=top_k,
            year_filter=None if year_filter == "All" else str(year_filter),
            topic_filter=None if topic_filter == "All" else str(topic_filter),
            decision_filter=None if decision_filter == "All" else str(decision_filter),
            return_trace=True,
        )

        st.session_state["last_results"] = results
        st.session_state["last_trace"] = trace
        st.session_state["last_query_info"] = query_info

    elif search_clicked and not active_query.strip():
        st.warning("Please enter a case description or upload a PDF before searching.")

    results = st.session_state.get("last_results", [])
    trace = st.session_state.get("last_trace")
    query_info = st.session_state.get("last_query_info")

    if not results and not trace:
        render_empty_state()
        return

    if trace and query_info and not results:
        st.warning("No matching precedents found. Try broadening your query or adjusting filters.")
        render_pipeline_dashboard(query_info, trace, results)
        return

    if results:
        loader = LegalDatasetLoader()
        dataset = loader.load()
        metadata_fields = ["case_summary", "key_issues", "decision_outcome", "law_sections"]
        metadata_available = any(
            field in dataset.columns and dataset[field].dropna().shape[0] > 0
            for field in metadata_fields
        )
        if not metadata_available:
            st.error("Dataset metadata columns are empty or incorrectly mapped.")
            return

        results_df = pd.DataFrame(results)
        render_results_overview(results, trace, query_info)

        results_tab, legal_tab, pipeline_tab = st.tabs(["Results", "Legal Guidance", "Pipeline"])

        with results_tab:
            render_section_header(
                "Ranked Matches",
                f"Top matching cases ({len(results)})",
                "Each result now opens into cleaner legal context, law sections, and reasoning views.",
            )
            for rank, result in enumerate(results, start=1):
                render_result_card(result, law_library, rank)

        with legal_tab:
            render_section_header(
                "Law Guidance",
                "Recommended statutory anchors and reasoning",
                "Use this section to move quickly from retrieved cases into the sections and observations most likely to matter.",
            )
            law_recommendations = results[0].get("recommended_law_sections", [])
            top_left, top_right = st.columns([1.02, 0.98], gap="large")
            with top_left:
                render_clickable_law_sections(law_recommendations[:5], law_library, show_scores=True)
            with top_right:
                render_reasoning_panels(results)

            render_distribution_charts(results_df)

        with pipeline_tab:
            render_pipeline_dashboard(query_info, trace, results)


if __name__ == "__main__":
    main()

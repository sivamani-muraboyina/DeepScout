import streamlit as st
import time
import os
from dotenv import load_dotenv

load_dotenv()

from agent.graph import run_research, run_followup
from agent.memory import MemoryManager
from utils.formatter import format_report_header, format_sources_panel, get_credibility_summary
from utils.exporter import export_markdown, export_pdf_bytes
from utils.history import save_report, load_all_reports, load_report, delete_report, get_history_stats

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="DeepScout",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        color: white;
    }
    .main-header h1 { margin: 0; font-size: 2.2rem; }
    .main-header p { margin: 0.5rem 0 0; opacity: 0.75; font-size: 1rem; }

    .step-card {
        background: #f8fafc;
        border-left: 4px solid #6366f1;
        padding: 0.6rem 1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.3rem 0;
        font-size: 0.9rem;
        color: #374151;
    }

    .metric-card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
    }
    .metric-card .value { font-size: 1.8rem; font-weight: 700; color: #1a1a2e; }
    .metric-card .label { font-size: 0.75rem; color: #6b7280; margin-top: 2px; }

    .source-badge-high { background: #dcfce7; color: #166534; padding: 2px 8px; border-radius: 20px; font-size: 0.75rem; font-weight: 500; }
    .source-badge-medium { background: #fef9c3; color: #854d0e; padding: 2px 8px; border-radius: 20px; font-size: 0.75rem; font-weight: 500; }
    .source-badge-low { background: #fee2e2; color: #991b1b; padding: 2px 8px; border-radius: 20px; font-size: 0.75rem; font-weight: 500; }

    .chat-user { background: #eef2ff; border-radius: 12px 12px 4px 12px; padding: 0.75rem 1rem; margin: 0.5rem 0; max-width: 85%; margin-left: auto; }
    .chat-agent { background: #f0fdf4; border-radius: 12px 12px 12px 4px; padding: 0.75rem 1rem; margin: 0.5rem 0; max-width: 90%; border-left: 3px solid #22c55e; }

    .history-card {
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 0.75rem;
        background: white;
    }
    .history-card:hover { border-color: #6366f1; }

    div[data-testid="stMarkdownContainer"] h2 { color: #1a1a2e; }
    .stButton > button { border-radius: 8px; }
    .stTextInput > div > div > input { border-radius: 8px; }
    .stSelectbox > div > div { border-radius: 8px; }
</style>
""", unsafe_allow_html=True)


def render_header():
    st.markdown("""
    <div class="main-header">
        <h1>🔬 DeepScout</h1>
        <p>Autonomous AI-powered research assistant · Powered by LangGraph + Groq + Tavily</p>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar():
    with st.sidebar:
        st.markdown("### ⚙️ Research Settings")

        output_mode = st.selectbox(
            "Output Mode",
            options=["summary", "deep_dive", "bullets"],
            format_func=lambda x: {
                "summary": "📄 Summary (250-300 words)",
                "deep_dive": "📚 Deep Dive (700-900 words)",
                "bullets": "🔹 Bullet Points"
            }[x],
            index=0
        )

        st.markdown("---")
        st.markdown("### 📖 How It Works")
        st.markdown("""
        1. **Decompose** — breaks query into sub-questions
        2. **Search** — Tavily web search per sub-question
        3. **Score** — credibility scoring per source
        4. **Synthesize** — LLM generates structured report
        5. **Export** — PDF or Markdown download
        """)

        st.markdown("---")
        st.markdown("### 🔑 API Keys")
        groq_ok = bool(os.getenv("GROQ_API_KEY"))
        tavily_ok = bool(os.getenv("TAVILY_API_KEY"))
        st.markdown(f"{'✅' if groq_ok else '❌'} Groq API")
        st.markdown(f"{'✅' if tavily_ok else '❌'} Tavily API")

        if not groq_ok or not tavily_ok:
            st.warning("Set API keys in `.env` file")

        st.markdown("---")
        stats = get_history_stats()
        st.markdown(f"**📁 Saved Reports:** {stats['total']}")

    return output_mode


def render_agent_steps(steps: list[str]):
    if steps:
        st.markdown("**🤖 Agent Steps**")
        for step in steps:
            st.markdown(f'<div class="step-card">{step}</div>', unsafe_allow_html=True)


def render_source_metrics(sources: list[dict]):
    stats = get_credibility_summary(sources)
    if stats["total"] == 0:
        return

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="metric-card"><div class="value">{stats["total"]}</div><div class="label">Sources Analyzed</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><div class="value" style="color:#16a34a">{stats["high"]}</div><div class="label">High Credibility</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><div class="value" style="color:#ca8a04">{stats["medium"]}</div><div class="label">Medium Credibility</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="metric-card"><div class="value">{stats["avg_score"]}</div><div class="label">Avg Trust Score</div></div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)


def render_sources_expander(sources: list[dict]):
    with st.expander(f"📚 View All Sources ({len(sources)})", expanded=False):
        for s in sources:
            tier = s.get("credibility_tier", "medium")
            badge_class = f"source-badge-{tier}"
            tier_label = {"high": "🟢 High", "medium": "🟡 Medium", "low": "🔴 Low"}.get(tier, "⚪")
            st.markdown(
                f'<span class="{badge_class}">{tier_label}</span> '
                f'**[{s.get("title", s.get("domain", "Source"))[:60]}]({s.get("url", "#")})** '
                f'— `{s.get("domain", "")}`',
                unsafe_allow_html=True
            )


def render_export_buttons(query: str, report: str, sources: list[dict], mode: str):
    st.markdown("### 📥 Export Report")
    col1, col2 = st.columns(2)

    with col1:
        md_content = export_markdown(query, report, sources, mode)
        st.download_button(
            label="⬇️ Download Markdown",
            data=md_content,
            file_name=f"research_{query[:30].replace(' ', '_')}.md",
            mime="text/markdown",
            use_container_width=True
        )
    with col2:
        pdf_bytes = export_pdf_bytes(query, report, sources, mode)
        st.download_button(
            label="⬇️ Download PDF",
            data=pdf_bytes,
            file_name=f"research_{query[:30].replace(' ', '_')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )


def render_history_tab():
    st.markdown("## 📁 Research History")
    reports = load_all_reports()

    if not reports:
        st.info("No saved reports yet. Run a research query to get started!")
        return

    stats = get_history_stats()
    c1, c2 = st.columns(2)
    c1.metric("Total Reports", stats["total"])
    c2.metric("Latest", stats["latest"] or "—")

    st.markdown("---")

    for r in reports:
        with st.container():
            mode_icon = {"summary": "📄", "deep_dive": "📚", "bullets": "🔹"}.get(r.get("mode", ""), "📄")
            col1, col2, col3 = st.columns([5, 2, 1])
            with col1:
                st.markdown(f"**{mode_icon} {r.get('query', 'Unknown')}**")
                st.caption(f"Saved: {r.get('saved_at', '—')} · {r.get('source_count', 0)} sources · {r.get('mode', '—')} mode")
            with col2:
                if st.button("📂 Load", key=f"load_{r['filename']}"):
                    st.session_state["loaded_report"] = r
                    st.session_state["active_tab"] = "research"
                    st.rerun()
            with col3:
                if st.button("🗑️", key=f"del_{r['filename']}"):
                    delete_report(r["filename"])
                    st.rerun()
            st.markdown("---")


def main():
    render_header()
    output_mode = render_sidebar()

    tab1, tab2 = st.tabs(["🔬 Research", "📁 History"])

    with tab1:
        # ── Load from history if triggered ──
        loaded = st.session_state.pop("loaded_report", None)
        if loaded:
            st.success(f"Loaded: **{loaded['query']}**")
            st.markdown(format_report_header(loaded["query"], loaded["mode"], len(loaded["sources"])))
            st.markdown(loaded["report"])
            render_source_metrics(loaded["sources"])
            render_sources_expander(loaded["sources"])
            render_export_buttons(loaded["query"], loaded["report"], loaded["sources"], loaded["mode"])
            return

        # ── Main research input ──
        st.markdown("### 🔎 Enter Research Topic")
        col1, col2 = st.columns([4, 1])
        with col1:
            query = st.text_input(
                "Research topic",
                placeholder="e.g. Future of electric vehicles in India",
                label_visibility="collapsed"
            )
        with col2:
            run_btn = st.button("🚀 Research", use_container_width=True, type="primary")

        # ── Research execution ──
        if run_btn and query.strip():
            groq_ok = bool(os.getenv("GROQ_API_KEY"))
            tavily_ok = bool(os.getenv("TAVILY_API_KEY"))
            if not groq_ok or not tavily_ok:
                st.error("❌ Missing API keys. Check your `.env` file.")
                return

            MemoryManager.clear_session(st.session_state)
            session = MemoryManager.create_session(st.session_state, query.strip())

            with st.spinner("🤖 Agent is researching..."):
                progress_placeholder = st.empty()
                steps_placeholder = st.empty()

                try:
                    result = run_research(query.strip(), output_mode)

                    session.add_message("user", query.strip())
                    session.add_message("assistant", result["report"])
                    if result.get("search_results"):
                        session.add_sources(result["search_results"])

                    st.session_state["last_result"] = result
                    st.session_state["last_query"] = query.strip()
                    st.session_state["last_mode"] = output_mode

                    save_report(query.strip(), result["report"], result.get("search_results", []), output_mode)

                except Exception as e:
                    st.error(f"❌ Agent error: {str(e)}")
                    return

            result = st.session_state.get("last_result")
            if result:
                render_agent_steps(result.get("steps_log", []))
                st.markdown("---")
                st.markdown(format_report_header(query.strip(), output_mode, len(result.get("search_results", []))))
                st.markdown(result["report"])
                st.markdown("---")
                render_source_metrics(result.get("search_results", []))
                render_sources_expander(result.get("search_results", []))
                st.markdown("---")
                render_export_buttons(query.strip(), result["report"], result.get("search_results", []), output_mode)

        # ── Show previous result if exists ──
        elif "last_result" in st.session_state and not run_btn:
            result = st.session_state["last_result"]
            last_query = st.session_state.get("last_query", "")
            last_mode = st.session_state.get("last_mode", "summary")

            render_agent_steps(result.get("steps_log", []))
            st.markdown("---")
            st.markdown(format_report_header(last_query, last_mode, len(result.get("search_results", []))))
            st.markdown(result["report"])
            st.markdown("---")
            render_source_metrics(result.get("search_results", []))
            render_sources_expander(result.get("search_results", []))
            st.markdown("---")
            render_export_buttons(last_query, result["report"], result.get("search_results", []), last_mode)

            # ── Conversational follow-up ──
            if MemoryManager.has_active_session(st.session_state):
                st.markdown("---")
                st.markdown("### 💬 Ask a Follow-up Question")
                st.caption("The agent remembers your research context")

                session = MemoryManager.get_session(st.session_state)
                followup_col1, followup_col2 = st.columns([4, 1])
                with followup_col1:
                    followup = st.text_input(
                        "Follow-up",
                        placeholder="e.g. Tell me more about government subsidies...",
                        label_visibility="collapsed",
                        key="followup_input"
                    )
                with followup_col2:
                    followup_btn = st.button("💬 Ask", use_container_width=True)

                if followup_btn and followup.strip():
                    with st.spinner("🤖 Researching follow-up..."):
                        try:
                            fu_result = run_followup(
                                topic=session.topic,
                                followup_query=followup.strip(),
                                conversation_context=session.get_context_string()
                            )
                            session.add_message("user", followup.strip())
                            session.add_message("assistant", fu_result["followup_answer"])
                            if fu_result.get("search_results"):
                                session.add_sources(fu_result["search_results"])

                        except Exception as e:
                            st.error(f"❌ Follow-up error: {str(e)}")
                            fu_result = None

                    if fu_result and fu_result.get("followup_answer"):
                        render_agent_steps(fu_result.get("steps_log", []))
                        st.markdown("#### 💬 Follow-up Answer")
                        st.markdown(fu_result["followup_answer"])

                # Show conversation history
                session = MemoryManager.get_session(st.session_state)
                if session and len(session.messages) > 2:
                    with st.expander(f"🗨️ Conversation History ({len(session.messages)} messages)"):
                        for msg in session.messages:
                            if msg.role == "user":
                                st.markdown(f'<div class="chat-user">👤 {msg.content[:200]}</div>', unsafe_allow_html=True)
                            else:
                                st.markdown(f'<div class="chat-agent">🤖 {msg.content[:300]}...</div>', unsafe_allow_html=True)

    with tab2:
        render_history_tab()


if __name__ == "__main__":
    main()

"""1-Page Interactive Streamlit Showcase: Chat + Agent Trace + Highlighted PyVis Graph + Wiki Viewer."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.agent.graph import AgenticGraphWiki
from src.config import get_settings
from src.graph.builder import load_graph
from src.viz.pyvis_export import ENTITY_COLORS, build_pyvis_html

st.set_page_config(
    page_title="RepoWiki-Graph — Agentic Knowledge Graph & Auto-Wiki",
    page_icon="🕸️",
    layout="wide",
)

SAMPLE_QUESTIONS = {
    "Multi-hop (Conflict)": "Tại sao đề xuất tối ưu độ trễ cho Enterprise Merchant lại bị chặn bởi quy định kiểm soát gian lận, và API nào bị ảnh hưởng trực tiếp?",
    "Multi-hop (Incident Chain)": "Trace the root-cause chain of INC-2025-09 from Redis configuration to LegacyLedger, and identify the ADR and error code introduced to prevent recurrence.",
    "Multi-hop (Webhook Storm)": "How did ERR-429-BURST trigger INC-2026-02 in WebhookDispatcher and what CircuitBreakerConfig parameters mitigated it?",
    "Single-hop (Local Fact)": "What is the default SYNC_FRAUD_TIMEOUT_MS and the P99 target in POL-SLA-01?",
    "Out-of-Scope (Abstain Test)": "Does NovaPay support Bitcoin Lightning Network payments and what is its settlement fee?",
}


@st.cache_resource
def load_resources():
    cfg = get_settings()
    graph, meta = load_graph(cfg.kg_path)
    agent = AgenticGraphWiki.from_settings(cfg)
    return cfg, graph, meta, agent


def main() -> None:
    st.title("🕸️ RepoWiki-Graph")
    st.caption("Agentic Knowledge Graph, Auto-Wiki & Multi-Hop Retrieval powered by Gemini + LangGraph")

    cfg = get_settings()
    if not cfg.kg_path.exists():
        st.warning(
            "Knowledge Graph chưa được khởi tạo. Hãy cấu hình `.env` rồi chạy lệnh sau trên terminal:\n\n"
            "`python -m src.cli build`"
        )
        return

    try:
        cfg, graph, meta, agent = load_resources()
    except Exception as exc:  # noqa: BLE001
        st.error(f"Không thể khởi tạo Agent: {exc}")
        return

    # Sidebar: Graph stats + Sample Queries + Legend
    with st.sidebar:
        st.header("Knowledge Graph Stats")
        c1, c2 = st.columns(2)
        c1.metric("Entities", graph.number_of_nodes())
        c2.metric("Relations", graph.number_of_edges())
        st.caption(f"Fast Tier: `{cfg.gemini_fast_model}`")
        st.caption(f"Reasoning Tier: `{cfg.gemini_reasoning_model}`")
        st.caption(f"Embedding: `{cfg.gemini_embedding_model}` ({cfg.gemini_embedding_dim}d)")

        st.divider()
        st.subheader("Quick Demo Questions")
        for label, qtext in SAMPLE_QUESTIONS.items():
            if st.button(label, use_container_width=True):
                st.session_state["prefill_question"] = qtext

        st.divider()
        only_hl = st.toggle("Chỉ hiển thị nhánh đồ thị vừa truy xuất", value=False)
        st.subheader("Entity Legend")
        for etype, color in ENTITY_COLORS.items():
            st.markdown(
                f"<span style='color:{color};font-weight:bold'>●</span> `{etype}`",
                unsafe_allow_html=True,
            )

    left_col, right_col = st.columns([1.05, 1.15], gap="large")

    with left_col:
        st.subheader("Ask the Documentation Agent")
        default_q = st.session_state.pop("prefill_question", "")
        with st.form("query_form", clear_on_submit=False):
            question = st.text_area(
                "Nhập câu hỏi (hỗ trợ cả Tiếng Việt & English):",
                value=default_q,
                height=90,
                placeholder="Ví dụ: ADR-014 xung đột với quy định nào và ảnh hưởng tới API nào?",
            )
            submitted = st.form_submit_button("Run Agentic Retrieval", type="primary")

        if submitted and question.strip():
            with st.spinner("Agent đang định tuyến, duyệt đồ thị tri thức và tự kiểm chứng..."):
                result = agent.ask(question.strip())
                st.session_state["last_result"] = result

        result = st.session_state.get("last_result")
        if result:
            badge_cols = st.columns(4)
            badge_cols[0].metric("Strategy", result["strategy"])
            badge_cols[1].metric("Steps", result["steps"])
            badge_cols[2].metric("Tokens", result["token_usage"]["total_tokens"])
            badge_cols[3].metric("Latency", f"{result['latency_sec']}s")

            if result["abstained"]:
                st.info("🛡️ Agent xác định câu hỏi nằm ngoài phạm vi tài liệu (Out-of-scope Abstention).")
            st.markdown("### Answer")
            st.markdown(result["answer"])

            if result.get("citations"):
                st.markdown("**Citations:** " + " · ".join(f"`{c}`" for c in result["citations"]))

            with st.expander("🔍 Agent Reasoning Trace (Router -> Tools -> Grader -> Synthesizer)", expanded=True):
                for entry in result.get("trace_logs", []):
                    node = entry.get("node", "")
                    step = entry.get("step", 0)
                    if node == "router_planner":
                        st.markdown(f"**[Step {step}] Router (`{entry['strategy']}`):** {entry['reasoning']}")
                        for tc in entry.get("planned_tools", []):
                            st.caption(f"→ `{tc['tool']}({tc['query']})` — {tc['rationale']}")
                    elif node == "tool_executor":
                        st.markdown(f"**[Step {step}] Tool Execution:**")
                        for ex in entry.get("executions", []):
                            st.json(ex)
                    elif node == "context_grader":
                        st.markdown(f"**[Step {step}] Grader Verdict (`{entry['verdict']}`):** {entry['reasoning']}")
                        if entry.get("missing_info"):
                            st.caption(f"Missing info: {entry['missing_info']}")
                    elif node == "synthesizer":
                        st.markdown(f"**[Step {step}] Synthesizer:** abstained=`{entry['abstained']}`, citations={entry['citations_count']}")

    with right_col:
        tab_graph, tab_wiki = st.tabs(["🕸️ Interactive Knowledge Graph", "📖 Auto-Generated Wiki"])

        with tab_graph:
            hl_nodes = result.get("visited_nodes", []) if result else []
            hl_edges = result.get("visited_edges", []) if result else []
            if hl_nodes:
                st.caption(
                    f"Đang tô sáng **{len(hl_nodes)} thực thể** và **{len(hl_edges)} quan hệ** Agent vừa duyệt qua (viền vàng)."
                )
            html_str = build_pyvis_html(
                graph=graph,
                highlight_nodes=hl_nodes,
                highlight_edges=hl_edges,
                only_highlighted=only_hl,
                height="620px",
            )
            components.html(html_str, height=640, scrolling=True)

        with tab_wiki:
            wiki_files = sorted(cfg.wiki_pages_dir.glob("*.md"))
            if not wiki_files:
                st.info("Chưa có trang Wiki nào trong `generated_wiki/pages/`.")
            else:
                names = [p.stem for p in wiki_files]
                default_idx = 0
                if result and result.get("wiki_pages_read"):
                    first_read = result["wiki_pages_read"][0]
                    if first_read in names:
                        default_idx = names.index(first_read)
                selected = st.selectbox("Chọn trang Wiki để xem:", names, index=default_idx)
                page_md = (cfg.wiki_pages_dir / f"{selected}.md").read_text(encoding="utf-8")
                st.markdown(page_md)


if __name__ == "__main__":
    main()

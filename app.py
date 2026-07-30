"""
Streamlit UI for the multi-agent research pipeline defined in pipeline.py

Run with:
    streamlit run streamlit_app.py

Place this file in the same folder as pipeline.py, agents.py, tools.py, and .env.
"""

import io
import queue
import sys
import threading
import time

import streamlit as st

from pipeline import run_research_pipeline

st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon="🔎",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _to_text(value) -> str:
    """Some LangChain chains return message objects instead of plain strings.
    This normalizes anything with a `.content` attribute down to text."""
    if hasattr(value, "content"):
        return value.content
    return str(value)


class _QueueWriter(io.TextIOBase):
    """A stdout-like object that pushes every write into a queue, so the
    main Streamlit thread can poll and render the agents' print() output
    while the pipeline runs in a background thread."""

    def __init__(self, q: "queue.Queue[str]"):
        self.q = q

    def write(self, s):
        if s:
            self.q.put(s)
        return len(s)

    def flush(self):
        pass


def _run_pipeline_in_thread(topic, out_queue, log_queue):
    old_stdout = sys.stdout
    sys.stdout = _QueueWriter(log_queue)
    try:
        result = run_research_pipeline(topic)
        out_queue.put(("success", result))
    except Exception as exc:  # surface any agent/tool error to the UI
        out_queue.put(("error", str(exc)))
    finally:
        sys.stdout = old_stdout


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------

st.session_state.setdefault("result", None)
st.session_state.setdefault("error", None)
st.session_state.setdefault("logs", "")
st.session_state.setdefault("running", False)

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.header("About")
    st.write(
        "This app runs a 4-step multi-agent research pipeline:\n\n"
        "1. **Search Agent** – finds recent, reliable sources\n"
        "2. **Reader Agent** – scrapes the most relevant page\n"
        "3. **Writer** – drafts a report from the research\n"
        "4. **Critic** – reviews the draft and gives feedback"
    )
    st.divider()
    show_logs = st.checkbox("Show live agent logs", value=True)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

st.title("🔎 Multi-Agent Research Assistant")
st.caption("Enter a topic and let the agents search, read, write, and critique a report for you.")

topic = st.text_input(
    "Research topic",
    placeholder="e.g. Impact of quantum computing on cryptography",
)

run_clicked = st.button(
    "Run research pipeline",
    type="primary",
    disabled=st.session_state.running or not topic.strip(),
)

if run_clicked and topic.strip():
    st.session_state.result = None
    st.session_state.error = None
    st.session_state.logs = ""
    st.session_state.running = True

    out_q: "queue.Queue" = queue.Queue()
    log_q: "queue.Queue" = queue.Queue()

    thread = threading.Thread(
        target=_run_pipeline_in_thread,
        args=(topic.strip(), out_q, log_q),
        daemon=True,
    )
    thread.start()

    log_placeholder = st.empty()

    with st.spinner("Agents are working on your research request... this can take a minute or two."):
        while thread.is_alive() or not out_q.empty():
            drained = False
            while not log_q.empty():
                st.session_state.logs += log_q.get()
                drained = True
            if drained and show_logs:
                log_placeholder.code(st.session_state.logs, language="text")

            if not out_q.empty():
                status, payload = out_q.get()
                if status == "success":
                    st.session_state.result = payload
                else:
                    st.session_state.error = payload
                break

            time.sleep(0.2)

        # final drain in case the pipeline finished between polls
        while not log_q.empty():
            st.session_state.logs += log_q.get()
        if show_logs:
            log_placeholder.code(st.session_state.logs, language="text")

    st.session_state.running = False
    st.rerun()

if st.session_state.error:
    st.error(f"Something went wrong while running the pipeline:\n\n{st.session_state.error}")

if st.session_state.result:
    result = st.session_state.result
    st.success("Research pipeline completed!")

    report_text = _to_text(result.get("report", ""))
    feedback_text = _to_text(result.get("feedback", ""))
    search_text = _to_text(result.get("search_results", ""))
    scraped_text = _to_text(result.get("scraped_content", ""))

    tab_report, tab_feedback, tab_search, tab_scraped, tab_logs = st.tabs(
        ["📄 Report", "🧐 Critic Feedback", "🔍 Search Results", "📚 Scraped Content", "🪵 Logs"]
    )

    with tab_report:
        st.markdown(report_text or "_No report generated._")
        if report_text:
            st.download_button(
                "Download report (.md)",
                data=report_text,
                file_name="research_report.md",
                mime="text/markdown",
            )

    with tab_feedback:
        st.markdown(feedback_text or "_No feedback generated._")

    with tab_search:
        st.text(search_text or "No search results.")

    with tab_scraped:
        st.text(scraped_text or "No scraped content.")

    with tab_logs:
        if st.session_state.logs:
            st.code(st.session_state.logs, language="text")
        else:
            st.write("No logs captured.")

elif not st.session_state.running:
    st.info("Enter a topic above and click **Run research pipeline** to get started.")
# Multi-Agent Research Assistant

An automated research pipeline where a team of AI agents collaborates to search, read, write, and critique a report on any topic you give it — with both a CLI and a Streamlit UI.

## How it works

The pipeline runs four stages in sequence, each handled by a dedicated agent/chain:

```
Topic
  │
  ▼
1. Search Agent   → finds recent, reliable sources on the web
  │
  ▼
2. Reader Agent    → picks the most relevant result and scrapes it for detail
  │
  ▼
3. Writer          → drafts a report from the combined research
  │
  ▼
4. Critic          → reviews the draft and returns feedback
  │
  ▼
Final report + feedback
```

## Features

- 🤖 Multi-agent pipeline built with LangChain/LangGraph-style agents
- 🖥️ Streamlit UI with live agent logs, tabbed results, and a downloadable report
- ⌨️ CLI mode for quick runs without a UI
- 📄 Structured output: search results, scraped content, draft report, and critic feedback

## Project structure

```
multi_agent/
├── agents.py           # Agent/chain definitions (search, reader, writer, critic)
├── pipeline.py          # Orchestrates the 4-stage pipeline (CLI entry point)
├── streamlit_app.py     # Streamlit UI for the pipeline
├── tools.py              # Tools used by the agents (search, scraping, etc.)
├── requirements.txt       # Python dependencies
├── .env                    # API keys and environment variables (not committed)
└── README.md
```

## Getting started

### 1. Clone the repo

```bash
git clone <your-repo-url>
cd multi_agent
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv .venv
.venv\Scripts\activate      # Windows
source .venv/bin/activate    # macOS/Linux

pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root with the API keys your agents/tools need, for example:

```
MISTRALAI_API_KEY=your_mistralai_api_key
# Add any other keys required by your search/reader tools (see tools.py)
```

### 4. Run it

**CLI:**

```bash
python pipeline.py
```

You'll be prompted to enter a research topic in the terminal.

**Streamlit UI:**

```bash
streamlit run app.py
```

This opens a browser tab where you can enter a topic, watch the agents work in real time, and view the report, critic feedback, search results, and scraped content in separate tabs.

## Example

Input topic: `Impact of quantum computing on cryptography`

Output includes:
- A list of the search results the Search Agent found
- The full text scraped from the most relevant source
- A written report synthesizing the research
- Critic feedback on the report's strengths and weaknesses

## Roadmap / ideas

- [ ] Add support for multiple sources instead of a single scraped page
- [ ] Let the Writer revise the report based on Critic feedback automatically
- [ ] Export the final report as PDF/Word
- [ ] Add caching to avoid re-searching the same topic

## License

Add your preferred license here (e.g. MIT).

# 🔬 DeepScout

> **Autonomous AI research assistant** that decomposes queries, executes multi-step web searches, scores source credibility, and synthesizes cited reports — with conversational follow-up and PDF/Markdown export.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![LangGraph](https://img.shields.io/badge/LangGraph-0.1+-purple?style=flat-square)
![Groq](https://img.shields.io/badge/Groq-Llama_3.3_70B-orange?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red?style=flat-square&logo=streamlit)
![Tavily](https://img.shields.io/badge/Tavily-Search_API-green?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)

---

## 🎯 What It Does

DeepScout is not a simple prompt wrapper. It is a **stateful, tool-using AI agent** that:

1. Takes a research topic from the user
2. **Autonomously decomposes** it into focused sub-questions
3. **Searches the web** for each sub-question using Tavily
4. **Scores source credibility** (government, academic, news vs blogs)
5. **Synthesizes** all findings into a structured, cited report
6. Supports **conversational follow-up** — the agent remembers your research context
7. **Saves all reports** locally with browseable history
8. **Exports** to PDF or Markdown with one click

---

## 🖥️ Screenshots

> *(Add your screenshots here after running the app)*

| Main Research UI | Agent Steps Panel | Source Credibility | Research History |
|---|---|---|---|
| ![main](screenshots/main.png) | ![steps](screenshots/steps.png) | ![sources](screenshots/sources.png) | ![history](screenshots/history.png) |

---

## 🏗️ Architecture

### High-Level Flow

```
User Query
    │
    ▼
┌─────────────────────────────────────────────────────────┐
│                    DeepScout                        │
│                                                         │
│  ┌──────────┐    ┌──────────┐    ┌──────────────────┐  │
│  │  Refine  │───▶│  Search  │───▶│   Synthesize     │  │
│  │  Query   │    │   Web    │    │   + Cite Report  │  │
│  └──────────┘    └──────────┘    └──────────────────┘  │
│       │               │                   │             │
│  Decompose       Tavily API          Groq LLM           │
│  into 3-4       per sub-q          (Llama 3.3 70B)     │
│  sub-questions  Score sources                           │
└─────────────────────────────────────────────────────────┘
    │
    ▼
Structured Report → Export (PDF / MD) → Save to History
    │
    ▼
Conversational Follow-up (with memory context)
```

---

### LangGraph State Machine

```
                    ┌─────────────────┐
                    │   START (input) │
                    └────────┬────────┘
                             │
              ┌──────────────┴──────────────┐
              │  route_after_start()         │
              │  is_followup?                │
              └──────┬───────────────┬───────┘
                     │ No            │ Yes
                     ▼               ▼
            ┌────────────┐  ┌────────────────┐
            │   refine   │  │    followup    │
            │  (decompose│  │  (search +     │
            │   query)   │  │   answer)      │
            └─────┬──────┘  └───────┬────────┘
                  │                 │
                  ▼                 │
          ┌──────────────┐          │
          │    search    │          │
          │  (Tavily ×N) │          │
          └──────┬───────┘          │
                 │                  │
                 ▼                  │
        ┌────────────────┐          │
        │  synthesize    │          │
        │  (LLM report)  │          │
        └───────┬────────┘          │
                │                   │
                └────────┬──────────┘
                         ▼
                      ┌──────┐
                      │  END │
                      └──────┘
```

---

### Agent State Schema

```python
class AgentState(TypedDict):
    query: str                   # Original user query
    output_mode: str             # summary | deep_dive | bullets
    refined: dict                # Decomposed sub-questions or suggestions
    search_results: list[dict]   # Tavily results with credibility scores
    report: str                  # Final synthesized report
    steps_log: list[str]         # Live agent reasoning steps
    followup_query: str          # Follow-up question (optional)
    followup_answer: str         # Follow-up answer (optional)
    conversation_context: str    # Recent chat history for context
    is_followup: bool            # Routing flag
```

---

### Project Structure

```
DeepScout/
├── app.py                    # Streamlit UI — all tabs, inputs, rendering
│
├── agent/
│   ├── __init__.py
│   ├── graph.py              # LangGraph StateGraph definition + compile
│   ├── nodes.py              # node_refine_query, node_search, node_synthesize, node_followup
│   ├── tools.py              # Tavily search + credibility scoring
│   ├── memory.py             # ResearchSession + MemoryManager
│   └── prompts.py            # All LLM prompt templates
│
├── utils/
│   ├── __init__.py
│   ├── formatter.py          # Report header, source panel, stats
│   ├── exporter.py           # PDF (reportlab) + Markdown export
│   └── history.py            # Local JSON report storage
│
├── data/
│   └── reports/              # Auto-created; stores research as .json
│
├── .streamlit/
│   └── config.toml           # Theme config for Streamlit
│
├── .env.example              # API key template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Agent Orchestration | **LangGraph 0.1+** | Stateful agent graph with conditional routing |
| LLM | **Groq (Llama 3.3 70B)** | Query decomposition, synthesis, follow-up |
| Web Search | **Tavily API** | Real-time web search optimized for LLM agents |
| UI | **Streamlit** | Interactive web interface, chat, export |
| PDF Export | **ReportLab** | Professional PDF generation |
| Memory | **Python dataclasses** | In-session conversation context |
| Storage | **Local JSON** | Persistent research history |
| Deployment | **Streamlit Cloud** | Free hosting with secrets management |

---

## 🚀 Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/DeepScout.git
cd DeepScout
```

### 2. Create and activate virtual environment

```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up API keys

```bash
cp .env.example .env
```

Edit `.env` and add your keys:
```
GROQ_API_KEY=your_groq_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

**Get your free API keys:**
- Groq: [console.groq.com](https://console.groq.com) — free tier, no card needed
- Tavily: [tavily.com](https://tavily.com) — 1,000 free searches/month

### 5. Run the app

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## ☁️ Deploy to Streamlit Cloud (Free)

1. Push your code to a **public GitHub repo** (make sure `.env` is in `.gitignore`)
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**
3. Select your repo, set `app.py` as the main file
4. Go to **Advanced settings → Secrets** and add:
```toml
GROQ_API_KEY = "your_groq_api_key_here"
TAVILY_API_KEY = "your_tavily_api_key_here"
```
5. Click **Deploy** — live URL in ~2 minutes

---

## 💡 Features In Detail

### 🔍 Query Decomposition
When you enter a topic, the LLM analyzes it:
- **Clear query** → breaks into 3–4 focused sub-questions for comprehensive coverage
- **Vague query** → suggests 3 refined, specific versions before searching

### 🌐 Multi-Step Web Search
Each sub-question is searched independently via Tavily's `advanced` depth mode, returning real-time results with metadata.

### 🏅 Source Credibility Scoring
Every source is scored by domain heuristics:
- 🟢 **High (80–95)** — `.gov`, `.edu`, Reuters, BBC, Nature, arXiv, IEEE
- 🟡 **Medium (50–70)** — Wikipedia, Forbes, TechCrunch, GitHub
- 🔴 **Low (20–40)** — Reddit, Quora, social media

### ✍️ Multi-Mode Synthesis
Choose your output format before running:
- **Summary** — 250–300 word overview, 2–3 paragraphs
- **Deep Dive** — 700–900 words with Overview, Findings, Analysis, Implications, Conclusion
- **Bullets** — 8–12 crisp key points with bold keywords

### 💬 Conversational Follow-Up
After the initial report, ask follow-up questions. The agent:
- Retains the research topic as context
- Searches specifically for the follow-up
- Answers in relation to what was already found
- Builds conversation history you can review

### 📁 Research History
Every report is auto-saved as a JSON file in `data/reports/`. The History tab lets you browse, reload, or delete past research.

### 📥 Export
- **Markdown** — clean `.md` file with report + source list
- **PDF** — formatted PDF with headers, body text, and source citations via ReportLab

---

## 📊 Sample Output

**Query:** *"What is the future of electric vehicles in India?"*
**Mode:** Deep Dive

```
## Deep Dive Report: Future of electric vehicles in India
Generated on June 13, 2025 · 11 sources analyzed

### Overview
India's electric vehicle market is experiencing rapid growth driven by government 
policy, rising fuel costs, and increased manufacturer investment... [Source: economictimes.com]

### Key Findings
- The Indian EV market is projected to reach $150 billion by 2030... [Source: livemint.com]
- FAME III scheme allocates ₹500 billion in subsidies for two and three-wheelers...
...

### Key Sources
economictimes.com · livemint.com · pib.gov.in · iea.org
```

---

## 📝 Resume Bullet

> Built **DeepScout**, an autonomous AI research assistant using LangGraph + Groq (Llama 3.3 70B) + Tavily — implements multi-step agentic search with query decomposition, source credibility scoring, conversation memory, and multi-format export (PDF/Markdown); deployed on Streamlit Cloud

---

## 🤝 Contributing

Pull requests welcome. For major changes, open an issue first.

---

## 📄 License

MIT — free to use, modify, and distribute.

---

*Built by [Your Name] · [LinkedIn](https://linkedin.com/in/yourprofile) · [GitHub](https://github.com/yourusername)*

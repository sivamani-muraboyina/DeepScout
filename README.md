# 🕵️ DeepScout — Autonomous AI Research Agent

> Give it a topic. It searches the web, scores sources, and writes a cited research report — with conversational follow-up and PDF/Markdown export.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![LangGraph](https://img.shields.io/badge/LangGraph-0.1+-purple)
![Groq](https://img.shields.io/badge/LLM-Groq%20LLaMA%203.3-orange)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red)
![Tavily](https://img.shields.io/badge/Search-Tavily%20API-green)
[![Live Demo](https://img.shields.io/badge/🚀%20Live%20Demo-Streamlit-FF4B4B?style=flat)](https://deepscout-by-siva.streamlit.app)

---

## 🚀 Live Demo

**[https://deepscout-by-siva.streamlit.app](https://deepscout-by-siva.streamlit.app)**

> No setup needed — type any research topic and get a cited report in seconds.

---

## 👔 For Recruiters — Try It in 60 Seconds

1. Open **[https://deepscout-by-siva.streamlit.app](https://deepscout-by-siva.streamlit.app)**
2. Type any topic — *"Future of electric vehicles in India"* or *"Impact of AI on healthcare"*
3. Pick an output mode — Summary, Deep Dive, or Bullet Points
4. Watch the agent think step-by-step, then read your cited report
5. Ask a follow-up question — the agent remembers your research context

> **What this demonstrates:** stateful LangGraph agent orchestration, multi-tool execution, source credibility scoring, conversation memory, and production deployment. Built and deployed solo.

---

## 📸 App Preview

### Main Research UI
![DeepScout Home](screenshots/main.png)

### Agent Steps Panel
![Agent Steps](screenshots/steps.png)

### Source Credibility Scoring
![Sources](screenshots/sources.png)

### Research History
![History](screenshots/history.png)

---

## ✨ Features

- 🔍 **Query Decomposition** — breaks your topic into 3–4 focused sub-questions automatically
- 🌐 **Multi-Step Web Search** — Tavily search per sub-question, real-time results
- 🏅 **Source Credibility Scoring** — rates every source: `.gov`, `.edu`, news vs blogs
- ✍️ **Three Output Modes** — Summary (300 words), Deep Dive (800 words), Bullet Points
- 💬 **Conversational Follow-Up** — ask follow-up questions with full research context memory
- 📁 **Research History** — every report auto-saved, browseable, reloadable
- 📥 **Export** — download any report as PDF or Markdown instantly
- 🤖 **Live Agent Reasoning** — watch every step the agent takes in real time

---

## 🏗️ Architecture

### System Architecture
![System Architecture](screenshots/architecture.png)

```
User browser → Streamlit (port 8501)
                    │
                    ▼
          LangGraph Agent
          ┌─────────────────────┐
          │  [1] Refine query   │ ← Groq (decompose)
          │  [2] Search web     │ ← Tavily API
          │  [3] Synthesize     │ ← Groq (report)
          │  [4] Follow-up      │ ← Groq (memory)
          └─────────────────────┘
                    │
          ┌─────────┴──────────┐
          ▼                    ▼
      Groq API           Tavily API
   (LLaMA 3.3 70B)   (web search)
```

### LangGraph State Machine
![LangGraph State Machine](screenshots/state_machine.png)

```
START
  │
  ▼
route_after_start()
  ├── new query → refine → search → synthesize → END
  └── follow-up → followup node (with memory context) → END
```

### Research Pipeline
![Research Pipeline](screenshots/pipeline.png)

```
Input query
  → [1] Query refiner (Groq) — decompose into sub-questions
  → [2] Web search (Tavily × N) — deduplicated results
  → [3] Credibility scorer — .gov/.edu/news vs blogs
  → [4] Synthesizer (Groq) — cited report in chosen mode
  → [5] Output — render + PDF/MD export + auto-save history
```

---

## 📁 Project Structure

```
DeepScout/
├── app.py                    # Streamlit UI — all tabs, inputs, rendering
│
├── agent/
│   ├── __init__.py
│   ├── graph.py              # LangGraph StateGraph — nodes, edges, routing
│   ├── nodes.py              # node_refine_query, node_search, node_synthesize, node_followup
│   ├── tools.py              # Tavily search + domain credibility scoring
│   ├── memory.py             # ResearchSession + MemoryManager
│   └── prompts.py            # All LLM prompt templates
│
├── utils/
│   ├── __init__.py
│   ├── formatter.py          # Report headers, source panel, credibility stats
│   ├── exporter.py           # PDF (ReportLab) + Markdown export
│   └── history.py            # Local JSON report storage and retrieval
│
├── data/
│   └── reports/              # Auto-created — stores research as .json files
│
├── .streamlit/
│   └── config.toml           # Streamlit theme config
│
├── screenshots/              # UI screenshots for README
├── .env.example              # API key template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Agent Orchestration** | LangGraph 0.1+ | Stateful agent graph with conditional routing |
| **LLM** | Groq — Llama 3.3 70B | Query decomposition, synthesis, follow-up answers |
| **Web Search** | Tavily API | Real-time search optimized for LLM agents |
| **Credibility Scoring** | Custom heuristics | Domain-based source trust rating |
| **Conversation Memory** | Python dataclasses | In-session multi-turn context |
| **PDF Export** | ReportLab | Professional formatted PDF generation |
| **UI** | Streamlit | Interactive web interface |
| **Storage** | Local JSON | Persistent research history |
| **Deployment** | Streamlit Cloud | Free hosting with secrets management |

---

## 🚀 Quick Start (Local)

### 1. Clone the repo
```bash
git clone https://github.com/sivamani-muraboyina/DeepScout.git
cd DeepScout
```

### 2. Create virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables
```bash
# Windows
copy .env.example .env

# Mac/Linux
cp .env.example .env
```

Open `.env` and add your keys:
```
GROQ_API_KEY=your_groq_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

**Get your free API keys:**
- Groq: [console.groq.com](https://console.groq.com) — free, no card needed
- Tavily: [tavily.com](https://tavily.com) — 1,000 free searches/month

### 5. Run the app
```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## ☁️ Deploy to Streamlit Cloud (Free)

1. Push your code to a **public GitHub repo**
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**
3. Select your repo, set `app.py` as the main file
4. Go to **Advanced settings → Secrets** and paste:
```toml
GROQ_API_KEY = "your_groq_api_key_here"
TAVILY_API_KEY = "your_tavily_api_key_here"
```
5. Click **Deploy** — live URL ready in ~2 minutes

---

## 📊 Sample Output

**Query:** *"What is the future of electric vehicles in India?"*
**Mode:** Deep Dive

```
## Deep Dive Report: Future of electric vehicles in India
Generated on June 13, 2026 · 11 sources analyzed

### Overview
India's electric vehicle market is experiencing rapid growth driven by government
policy, rising fuel costs, and increased manufacturer investment...

### Key Findings
- The Indian EV market is projected to reach $150 billion by 2030
- FAME III scheme allocates ₹500 billion in subsidies for two and three-wheelers...

### Key Sources
pib.gov.in · iea.org · economictimes.com · livemint.com
```

---

## 📝 Resume Bullet

> Built **DeepScout**, an autonomous AI research agent using LangGraph + Groq (Llama 3.3 70B) + Tavily — implements multi-step agentic search with query decomposition, source credibility scoring, conversation memory, and multi-format report export (PDF/Markdown); deployed on Streamlit Cloud

---

## 🛠️ Environment Variables

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | ✅ Yes | Get free at [console.groq.com](https://console.groq.com) |
| `TAVILY_API_KEY` | ✅ Yes | Get free at [tavily.com](https://tavily.com) |

---

## 🙏 Acknowledgements

- [Groq](https://groq.com) for blazing fast LLM inference
- [LangGraph](https://langchain-ai.github.io/langgraph) for agent orchestration
- [Tavily](https://tavily.com) for LLM-optimized web search
- [Streamlit](https://streamlit.io) for the UI framework
- [ReportLab](https://www.reportlab.com) for PDF generation

---

## 📬 Contact

**Sivamani Muraboyina**
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=flat&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/sivamani-muraboyina-5873b52a7/)
[![Email](https://img.shields.io/badge/Email-D14836?style=flat&logo=gmail&logoColor=white)](mailto:sivamani.m23@iiits.in)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white)](https://github.com/sivamani-muraboyina)

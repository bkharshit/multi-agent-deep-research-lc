# ResearchMind 🔬
### Multi-Agent Deep Research Orchestrator

ResearchMind is an advanced AI deep research orchestrator that leverages a multi-agent system built on LangChain and LangGraph to perform comprehensive research, scraping, synthesis, and peer review on any technical topic.

---

## 🚀 Key Features

* **Multi-Agent Pipeline**:
  1. 🔍 **Discovery Agent**: Formulates queries and gathers reliable web sources.
  2. 📄 **Reader Agent**: Scrapes and extracts deep text content from primary technical URLs.
  3. ✍️ **Writer Chain**: Synthesizes gathered intelligence into a cohesive, structured markdown report.
  4. 🧐 **Critic Chain**: Audits the generated report, checks facts, and gives an evaluation score.
* **Streamlit UI**:
  - Live progress tracking with per-step latency timers.
  - Formatted research report viewer with markdown rendering.
  - In-expander raw outputs from each agent for complete transparency.
  - Interactive history section to load previous research sessions.
  - Export research reports directly as Markdown (`.md`) files.

---

## 🛠️ Architecture & Flow

```mermaid
graph TD
    A[User Input Topic] --> B[🔍 Discovery Agent]
    B -->|Tavily Web Search| C[📄 Reader Agent]
    C -->|Scrapes Top Resource| D[✍️ Writer Chain]
    D -->|Drafts Markdown Report| E[🧐 Critic Chain]
    E -->|Audits & Scores| F[Final Deliverable & History Archive]
```

---

## 📦 Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/multi-agent-deep-research-lc.git
cd multi-agent-deep-research-lc
```

### 2. Configure environment variables
Create a `.env` file in the root directory:
```env
GOOGLE_API_KEY="your-google-api-key"
Tavily_API_KEY="your-tavily-api-key"
```

### 3. Install dependencies
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Run the application
```bash
streamlit run app.py
```

---

## 📄 License
This project is licensed under the MIT License.

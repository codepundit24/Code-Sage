# 🤖 RobotArena AI Advisor: RAG-Powered Unity Codebase Intelligence

An offline, privacy-first Retrieval-Augmented Generation (RAG) tool designed for Unity C# codebases. It indexes scripts into a vector database, performs semantic code retrieval, and uses local LLMs to deliver architectural audits, Garbage Collection (GC) optimization recommendations, and decoupled refactoring suggestions.

---

## 🖥️ Interactive Architecture Advisor

Developers can query specific combat scripts, evaluate component decoupling, and inspect retrieved vector context directly.

![AI Advisor Interface](assets/advisor_ui.png)

---

## 📊 Automated Codebase Audit & GC Diagnostics

Generates comprehensive static analysis reports highlighting Garbage Collection (GC) pressure in game loops, component coupling, and suggested C# refactorings.

![Audit Report Sample](assets/audit_report.png)


## 📌 Architecture Overview

```mermaid
graph TD
    A[Unity C# Scripts .cs] --> B[Code Chunker <br/>RecursiveCharacterTextSplitter]
    B --> C[HuggingFace Embeddings <br/>all-MiniLM-L6-v2]
    C --> D[(ChromaDB Vector Store <br/>Local Persistence)]
    
    subgraph Query Pipeline
        E[User Query via Streamlit UI] --> F[Context Retrieval]
        D -.->|Semantic Search| F
        F --> G[Local LLM <br/>Phi-3 via Ollama]
        G --> H[Actionable Audit & Refactoring Advice]
    end
```

## 🚀 Key Features

* **Zero Cloud Dependence & Data Privacy:** Runs 100% locally on your machine using local embeddings and Ollama inference.
* **C# AST-Aware Chunking:** Intelligently splits C# scripts preserving class definitions, methods, and interface signatures.
* **Semantic Vector Retrieval:** ChromaDB vector index backed by `sentence-transformers/all-MiniLM-L6-v2` for sub-second code snippet matching.
* **Unity-Specific Architectural Audits:** Evaluates code for high-frequency `Update()` allocations, GC spikes, singleton coupling, and lifecycle race conditions.
* **Streamlit Web Dashboard:** Interactive UI with codebase query capabilities, retrieved chunk inspection, and automated full audit markdown report generation (`AUDIT_REPORT.md`).

---

## 🛠️ Tech Stack

* **Language:** Python 3.10+
* **Framework:** LangChain, LangChain-Chroma, LangChain-Community
* **Vector Store:** ChromaDB
* **Embeddings:** HuggingFace `all-MiniLM-L6-v2`
* **Inference Engine:** Ollama (`phi3` / `llama3`)
* **Frontend:** Streamlit

---

## ⚙️ Installation & Setup

### 1. Clone the Repository
```bash
git clone [https://github.com/codepundit24/RobotArena-AI-Advisor.git](https://github.com/codepundit24/RobotArena-AI-Advisor.git)
cd RobotArena-AI-Advisor
```

### 2. Set Up Virtual Environment
```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

## 4. Ensure Local Ollama is running
Pull and serve the target model:
```bash
ollama run phi3
```

### 💻 Usage
1. Ingest Your Unity Codebase
Edit UNITY_ASSET_PATH inside ingest.py to point to your Unity project's Assets folder:

```python
UNITY_ASSETS_PATH = r"D:\path\to\your\UnityProject\Assets"
```
Run the ingestion pipeline to generate the vector database:
```bash
python ingest.py
```

2. Launch interactive Web UI
Run the streamlit dashboard:
```bash
streamlit run app.py --server.fileWatcherType none
```

Open your browser at http://localhost:8501 to start querying your codebase or trigger a Full Codebase Audit.

### 📄 Example Audit Output (AUDIT_REPORT.md)
The advisor analyzes indexed scripts and flags critical game-loop issues:

-GC Allocations in Update Loops: Catches heap allocations like dynamic string formatting or instantiation in per-frame calls.

-Decoupled Architecture: Suggests converting tight direct calls into C# Action / UnityEvent patterns.

-Combat & AI Responsiveness: Recommends tick-based timer intervals or Coroutines over frame-by-frame calculations.
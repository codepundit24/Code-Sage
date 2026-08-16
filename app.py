import streamlit as st
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
import ollama

st.set_page_config(page_title = "RobotArena AI Advisor", page_icon="🤖", layout="wide")

DB_PERSIST_DIR = "./robot_arena_chroma_db"
MODEL_NAME="phi3"

@st.cache_resource
def load_vector_db():
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    return Chroma(persist_directory=DB_PERSIST_DIR, embedding_function=embeddings)

vector_db = load_vector_db()

def get_code_context(query, k=4):
    results = vector_db.similarity_search(query,k=k)
    context_blocks = []
    for i, doc in enumerate(results, 1):
        file_name = doc.metadata.get("file_name", "Unknown")
        rel_path = doc.metadata.get("relative_path","")
        context_blocks.append(f"### File: {file_name} ({rel_path})\n```csharp\n{doc.page_content}\n```")

    return "\n\n".join(context_blocks)

def run_query(query,context):
    system_prompt= (
        "You are an expert Unity Game Architect and C# Performance Engineer. "
        "Analyze the provided C# scripts from the 'RobotArena' project and provide "
        "actionable refactoring, GC allocation fixes, and game mechanics advice. "
        "Strictly reference actual classes, methods, and variables. Provide optimized C# snippets."
    )

    user_prompt = f"[ROBOTARENA CODEBASE CONTEXT]\n{context}\n\n[USER QUESTION]\n{query}"

    response = ollama.chat(
        model=MODEL_NAME,
        messages= [
            {"role":"system", "content":system_prompt},
            {"role":"user", "content": user_prompt}
        ],
        options={"num_thread":4}
    )
    return response['message']['content']

#Ui Layout
st.title("🤖 Robotarena AI Architechture Advisor")
st.caption("RAG-Powered Unity C# Performance & Architecture Reviewer ")

#Sidebar 
with st.sidebar:
    st.header(" Project Controls")
    if st.button(" Run Full Codebase Audit", use_container_width=True):
        with st.spinner("Scanning entire codebase & generating audit report..."):
            audit_context = get_code_context("GameManager PlayerController EnemyAI Combot Health", k=6)
            audit_query = (
                "Perform a comprehensive architechtural audit on RobotArena. "
                "Check for: 1. GC allocations in Update loops 2. Code coupling 3. Combat responsiveness. "
                "Provide a structured summary report"
            )
            report = run_query(audit_query,audit_context)

            with open("AUDIT_REPORT.md","w", encoding="utf-8") as f:
                f.write(report)

            st.success("Audit complete! Saved to 'AUDIT_REPORT.md`")
            st.download_button("Download Audit Report",report, file_name="AUDIT_REPORT.md")

    #One-clicked sync button
    if st.button(" Sync & Re-Index Codebase", use_container_width=True):
        with st.spinner("Re-indexing updated scripts..."):
            import ingest
            ingest.build_vector_db()
            st.cache_resource.clear() # cache will refresh
            st.success("Codebase synced successfully !")

#Chat Interface
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask: e.g. How to optimize combat script? "):
    st.session_state.messages.append({"role":"user","content":prompt})
    with st.chat_message("user"):
        st.markdown(prompt)


    with st.chat_message("assistant"):
        with st.spinner("Analyzing codebase context..."):
            context = get_code_context(prompt)
            with st.expander("View Retrieved Context Chunks"):
                st.markdown(context)

            response_text = run_query(prompt,context)
            st.markdown(response_text)

    st.session_state.messages.append({"role":"assistant","content":response_text})
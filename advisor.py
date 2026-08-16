import sys
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
import ollama

DB_PERSIST_DIR = "./robot_arena_chroma_db"
MODEL_NAME = "phi3"

embeddings = HuggingFaceEmbeddings(model_name = "all-MiniLM-L6-v2")
vector_db = Chroma(persist_directory=DB_PERSIST_DIR, embedding_function=embeddings)

def get_code_context(query, k=4):
    """Relevant C# code chunks and file names being fetch"""
    results = vector_db.similarity_search(query, k=k)
    context_blocks = []

    for i, doc in enumerate(results, 1):
        file_name = doc.metadata.get("file_name", "Unknown")
        rel_path = doc.metadata.get("relative_path", "")
        context_blocks.append(
            f"--- SOURCE #{i}: {file_name}({rel_path}) ---\n{doc.page_content}\n"
        )
        return "\n".join(context_blocks)

def ask_advisor(query):
    print("\n Fetching relevant scripts from vector db...")
    context = get_code_context(query)

    system_prompt = (
        "You are an expert Unity Game Architect, C# Performance Engineer, and Technical Advisor. "
        "Your role is to analyze the provided C# scripts from the 'RobotArena' project and provide "
        "actionable refactoring, architecture improvements, GC allocation fixes, and game mechanics advice.\n\n"
        "Rules:\n"
        "1. Strictly reference the actual classes, functions, and variables present in the context.\n"
        "2. Spot potential Unity-specific issues (e.g., allocations in Update(), missing null checks, improper Physics calls).\n"
        "3. Provide clean C# code snippets for suggested improvements.\n"
        "4. Be direct, technical, and concise."
    )

    user_prompt = f"""[ROBOTARENA CODEBASE CONTEXT]
    {context}
    [USER QUESTION]
    {query}
    [ADVISOR RECOMMENDATION]"""

    print("Generating AI Analysis via Local Ollama...")
    try:
        response = ollama.chat(
            model=MODEL_NAME,
            messages=[
                {"role": "system","content":system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            options={"num_thread":4},
            stream=True
        )
        print("\n" + "="*50+ "ADVISOR REPORT "+"="*50+"\n")
        for chunk in response:
            print(chunk['message']['content'],end='', flush=True)
        print("\n\n"+"="*116+ "\n")

    except Exception as e:
        print(f"\n Error connecting to Ollama: {e}")
        print("Make sure Ollama is running in background ('ollama serve' or Ollama app).")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
    else:
        query = "Analyze the combat and enemy AI system. How can we optimize performance and improve gameplay responsiveness?"

    ask_advisor(query)
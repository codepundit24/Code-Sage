import os
import glob
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

UNITY_ASSETS_PATH = r"D:\UNITY\RobotArena\Assets"
DB_PERSIST_DIR = "./robot_arena_chroma_db"

def load_unity_scripts(base_path):
    documents = []

    pattern = os.path.join(base_path, "**", "*.cs")
    cs_files = glob.glob(pattern,recursive=True)

    print(f"Total C# Scripts Found: {len(cs_files)}")

    for file_path in cs_files:
        try:
            loader = TextLoader(file_path, encoding="utf-8")
            docs = loader.load()
            for doc in docs:
                doc.metadata["file_name"] = os.path.basename(file_path)
                doc.metadata["relative_path"] = os.path.relpath(file_path,base_path)
                documents.append(doc)

        except Exception as e:
            print(f"Error reading {file_path}: {e}")

    return documents

def build_vector_db():
    docs = load_unity_scripts(UNITY_ASSETS_PATH)
    if not docs:
        print("Check path , if there is no script")
        return

    text_splitter = RecursiveCharacterTextSplitter.from_language(
        language = "csharp",
        chunk_size = 1000,
        chunk_overlap = 150
    )

    chunks = text_splitter.split_documents(docs)
    print(f"Created {len(chunks)} code chunks for indexing.")

    print("Generating local embeddings....")
    embeddings = HuggingFaceEmbeddings(model_name = "all-MiniLM-L6-v2")

    vector_db = Chroma.from_documents(
        documents = chunks,
        embedding = embeddings,
        persist_directory = DB_PERSIST_DIR
    )

    print("Vector Database build complete and saved")

if __name__ == "__main__":
    build_vector_db()
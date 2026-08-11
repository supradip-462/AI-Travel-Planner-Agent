from typing import List

def load_and_split(paths: List[str]):
    try:
        from langchain.document_loaders import PyPDFLoader, TextLoader
        from langchain.text_splitter import RecursiveCharacterTextSplitter
    except Exception:
        raise ImportError("LangChain document loaders or text splitter not installed. Please install 'langchain' to use document ingestion.")
    docs = []
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    for p in paths:
        if p.lower().endswith(".pdf"):
            loader = PyPDFLoader(p)
        else:
            loader = TextLoader(p, encoding="utf8")
        raw = loader.load()
        docs.extend(splitter.split_documents(raw))
    return docs

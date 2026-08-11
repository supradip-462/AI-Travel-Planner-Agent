import os
from pathlib import Path
from typing import List, Optional

# Load .env from the project root (two levels up from this file).
# override=False so an already-set env var (e.g. from a CI secret) wins.
try:
    from dotenv import load_dotenv as _load_dotenv
    _load_dotenv(Path(__file__).parent.parent / ".env", override=False)
except ImportError:
    pass  # python-dotenv not installed; rely on env vars being set externally

# ---------------------------------------------------------------------------
# LangChain v0.2+ split the monolithic package into:
#   langchain-google-genai  → chat model + embeddings for Gemini
#   langchain-community     → PyPDFLoader, TextLoader, Chroma (legacy)
#   langchain-chroma        → preferred Chroma integration
#   langchain-text-splitters→ RecursiveCharacterTextSplitter
#   langchain               → RetrievalQA chain (still in core)
# ---------------------------------------------------------------------------

GOOGLE_GA_AVAILABLE = False
FALLBACK_CHAT = None
FALLBACK_EMBED = None

try:
    from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
    GOOGLE_GA_AVAILABLE = True
except Exception:
    try:
        from langchain_community.chat_models import ChatOpenAI as FallbackChat
        FALLBACK_CHAT = FallbackChat
    except Exception:
        FALLBACK_CHAT = None
    try:
        from langchain_community.embeddings import OpenAIEmbeddings as FallbackEmbeddings
        FALLBACK_EMBED = FallbackEmbeddings
    except Exception:
        FALLBACK_EMBED = None

CHROMA_DIR = os.path.join(os.path.dirname(__file__), "./_chroma")

_vectorstore = None
_llm = None


def _get_chroma_class():
    """Return the Chroma class, preferring langchain-chroma over langchain-community."""
    try:
        from langchain_chroma import Chroma
        return Chroma
    except ImportError:
        pass
    try:
        from langchain_community.vectorstores import Chroma
        return Chroma
    except ImportError:
        raise ImportError(
            "Chroma vectorstore not available. "
            "Install 'langchain-chroma' and 'chromadb'."
        )


def init_agent():
    global _llm, _vectorstore
    if _llm is None:
        api_key = os.environ.get("GOOGLE_API_KEY")
        if GOOGLE_GA_AVAILABLE:
            if not api_key:
                raise EnvironmentError(
                    "Set GOOGLE_API_KEY in your environment (see README)"
                )
            _llm = ChatGoogleGenerativeAI(
                google_api_key=api_key, model="gemini-3.6-flash"
            )
        else:
            if FALLBACK_CHAT is not None:
                _llm = FALLBACK_CHAT(temperature=0.2)
            else:
                raise ImportError(
                    "No supported chat model available. "
                    "Install langchain-google-genai or langchain-openai."
                )

    if _vectorstore is None:
        Chroma = _get_chroma_class()
        if GOOGLE_GA_AVAILABLE:
            embedding = GoogleGenerativeAIEmbeddings(
                google_api_key=os.environ.get("GOOGLE_API_KEY"),
                model="models/gemini-embedding-2",
            )
        elif FALLBACK_EMBED is not None:
            embedding = FALLBACK_EMBED()
        else:
            raise ImportError(
                "No supported embeddings available. "
                "Install langchain-google-genai or langchain-openai."
            )
        _vectorstore = Chroma(
            persist_directory=CHROMA_DIR, embedding_function=embedding
        )
    return _llm, _vectorstore


def ingest_documents(paths: List[str]):
    """Load PDFs and text files, split and add to Chroma."""
    try:
        from langchain_community.document_loaders import PyPDFLoader, TextLoader
    except ImportError:
        raise ImportError(
            "langchain-community is not installed. "
            "Run: pip install langchain-community pypdf"
        )
    try:
        from langchain_text_splitters import RecursiveCharacterTextSplitter
    except ImportError:
        # Older fallback path
        from langchain.text_splitter import RecursiveCharacterTextSplitter  # type: ignore

    if GOOGLE_GA_AVAILABLE:
        embedding = GoogleGenerativeAIEmbeddings(
            google_api_key=os.environ.get("GOOGLE_API_KEY"),
            model="models/gemini-embedding-2",
        )
    elif FALLBACK_EMBED is not None:
        embedding = FALLBACK_EMBED()
    else:
        raise ImportError("No supported embeddings available for ingestion.")

    Chroma = _get_chroma_class()

    docs = []
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    for p in paths:
        if p.lower().endswith(".pdf"):
            loader = PyPDFLoader(p)
        else:
            loader = TextLoader(p, encoding="utf8")
        docs.extend(splitter.split_documents(loader.load()))

    vect = Chroma(persist_directory=CHROMA_DIR, embedding_function=embedding)
    vect.add_documents(docs)
    return True


def plan_trip(
    destination: str,
    start_date: str,
    end_date: str,
    budget: float,
    preferences: Optional[str] = "",
) -> str:
    llm, vect = init_agent()
    retriever = vect.as_retriever(search_kwargs={"k": 6})

    # Use modern LCEL chain instead of deprecated RetrievalQA.
    # langchain_core is a mandatory dependency of langchain, always available.
    from langchain_core.prompts import PromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    from langchain_core.runnables import RunnablePassthrough

    template = (
        "You are an expert travel planner. Use the context below if relevant.\n\n"
        "Context:\n{context}\n\n"
        "Request: {question}\n\n"
        "Create a detailed 5-part travel plan including itinerary, hotel suggestions, "
        "weather summary, and a short packing list."
    )
    prompt_tmpl = PromptTemplate.from_template(template)

    def _format_docs(docs):
        return "\n\n".join(d.page_content for d in docs)

    chain = (
        {
            "context": retriever | _format_docs,
            "question": RunnablePassthrough(),
        }
        | prompt_tmpl
        | llm
        | StrOutputParser()
    )

    question = (
        f"Plan a trip to {destination} from {start_date} to {end_date}. "
        f"Budget: {budget}. Preferences: {preferences}."
    )
    return chain.invoke(question)

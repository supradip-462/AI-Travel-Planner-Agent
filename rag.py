import os
from langchain.chat_models import ChatGoogleGenerativeAI
from langchain.chains import ConversationalRetrievalChain
from langchain.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter

from embeddings import get_embeddings

def build_vectorstore(docs, persist_dir=None, api_key=None):
    persist_dir = persist_dir or os.environ.get('CHROMA_PERSIST_DIR', './.chromadb')
    embed = get_embeddings(api_key=api_key)
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    texts = splitter.split_documents(docs)
    vect = Chroma.from_documents(texts, embed, persist_directory=persist_dir)
    vect.persist()
    return vect

def create_conversational_chain(persist_dir=None, api_key=None):
    key = api_key or os.environ.get('GOOGLE_API_KEY')
    if not key:
        raise ValueError('Missing GOOGLE_API_KEY')
    llm = ChatGoogleGenerativeAI(api_key=key, model='gpt-4o-mini')
    persist_dir = persist_dir or os.environ.get('CHROMA_PERSIST_DIR', './.chromadb')
    vect = Chroma(persist_directory=persist_dir, embedding_function=get_embeddings(api_key=key))
    retriever = vect.as_retriever(search_kwargs={'k': 4})
    chain = ConversationalRetrievalChain.from_llm(llm, retriever)
    return chain

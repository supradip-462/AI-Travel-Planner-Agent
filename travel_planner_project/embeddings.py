import os
from langchain.embeddings import GoogleGenerativeAIEmbeddings


def get_embeddings(api_key=None):
    key = api_key or os.environ.get('GOOGLE_API_KEY')
    if not key:
        raise ValueError('Missing GOOGLE_API_KEY for embeddings')
    return GoogleGenerativeAIEmbeddings(api_key=key)

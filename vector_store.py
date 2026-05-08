import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction


client = chromadb.Client()
embedding_function = DefaultEmbeddingFunction()

collection = client.get_or_create_collection(
    name="repository_code",
    embedding_function=embedding_function,
)

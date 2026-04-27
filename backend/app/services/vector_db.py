import chromadb
from chromadb.config import Settings as ChromaSettings
from ..core.config import settings
import os

class VectorDB:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.CHROMA_DB_PATH)
        self.collection_name = "pdf_documents"
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, ids, documents, metadatas, embeddings):
        self.collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings
        )

    def query(self, query_embeddings, n_results=5, where=None):
        return self.collection.query(
            query_embeddings=query_embeddings,
            n_results=n_results,
            where=where
        )

    def delete_by_metadata(self, filter):
        self.collection.delete(where=filter)

vector_db = VectorDB()

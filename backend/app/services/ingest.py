import fitz  # PyMuPDF
import httpx
import logging
from typing import List, Dict
from ..core.config import settings
from .vector_db import vector_db

logger = logging.getLogger("RAG-Ingest")

class IngestService:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_EMBED_MODEL

    async def get_embeddings_ollama(self, texts: List[str]) -> List[List[float]]:
        embeddings = []
        async with httpx.AsyncClient(timeout=60.0) as client:
            for text in texts:
                response = await client.post(
                    f"{self.base_url}/api/embeddings",
                    json={"model": self.model, "prompt": text}
                )
                response.raise_for_status()
                embeddings.append(response.json()["embedding"])
        return embeddings

    def extract_text_from_pdf(self, file_path: str) -> List[Dict]:
        doc = fitz.open(file_path)
        pages_content = []
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text()
            if text.strip():
                pages_content.append({
                    "page_number": page_num + 1,
                    "text": text
                })
        return pages_content

    def chunk_text(self, text: str, chunk_size: int = 800, overlap: int = 150) -> List[str]:
        # Optimized chunk size for Mistral (800 chars ~ 200 tokens)
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunks.append(text[start:end])
            start += chunk_size - overlap
        return chunks

    async def process_pdf(self, file_path: str, user_id: str, pdf_id: str):
        logger.info(f"Processing PDF {pdf_id} for user {user_id}")
        pages = self.extract_text_from_pdf(file_path)
        
        all_chunks = []
        all_metadatas = []
        all_ids = []
        
        for page in pages:
            chunks = self.chunk_text(page["text"])
            for i, chunk in enumerate(chunks):
                all_chunks.append(chunk)
                all_metadatas.append({
                    "user_id": user_id,
                    "pdf_id": pdf_id,
                    "page_number": page["page_number"]
                })
                all_ids.append(f"{pdf_id}_{page['page_number']}_{i}")

        logger.info(f"Generated {len(all_chunks)} chunks. Starting embeddings...")
        
        # Batch embed using Ollama
        embeddings = await self.get_embeddings_ollama(all_chunks)

        # Store in ChromaDB
        vector_db.add_documents(
            ids=all_ids,
            documents=all_chunks,
            metadatas=all_metadatas,
            embeddings=embeddings
        )
        logger.info(f"Successfully ingested {pdf_id} into Vector DB.")

ingest_service = IngestService()

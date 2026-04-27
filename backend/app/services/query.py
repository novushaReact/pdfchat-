import httpx
import logging
import time
from typing import List, Optional, Dict
from ..core.config import settings
from .vector_db import vector_db
from ..utils.db import db

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("RAG-Query")

class QueryService:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.llm_model = settings.OLLAMA_LLM_MODEL
        self.embed_model = settings.OLLAMA_EMBED_MODEL

    async def get_embedding_ollama(self, text: str) -> List[float]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.base_url}/api/embeddings",
                json={"model": self.embed_model, "prompt": text}
            )
            response.raise_for_status()
            return response.json()["embedding"]

    async def answer_question(self, question: str, user_id: str, pdf_id: Optional[str] = None):
        start_time = time.time()
        logger.info(f"User {user_id} asked: {question[:50]}...")

        # 1. Embed query
        query_embedding = await self.get_embedding_ollama(question)

        # 2. Retrieve relevant chunks
        if pdf_id:
            where_filter = {"$and": [{"user_id": user_id}, {"pdf_id": pdf_id}]}
        else:
            where_filter = {"user_id": user_id}

        results = vector_db.query(
            query_embeddings=[query_embedding],
            n_results=7, # Increased for reranking potential
            where=where_filter
        )

        # Basic Reranking: Sort by distance (ChromaDB does this, but we can filter low confidence)
        context_list = []
        for doc, dist in zip(results['documents'][0], results['distances'][0]):
            if dist < 0.6: # Cosine distance threshold (lower is better)
                context_list.append(doc)
        
        # Take top 4 for Mistral context window efficiency
        context = "\n---\n".join(context_list[:4])
        logger.info(f"Retrieved {len(context_list)} relevant chunks for query.")

        # 3. Get Conversation History from MongoDB
        history = await db.get_chat_history(user_id, pdf_id or "general", limit=5)
        history_str = ""
        for msg in history:
            history_str += f"{msg['role'].upper()}: {msg['content']}\n"

        # 4. Generate answer using optimized prompt
        system_prompt = f"""You are a precise AI assistant. 
        CHAT HISTORY:
        {history_str}
        
        CONTEXT:
        {context}

        INSTRUCTION:
        Answer the following QUESTION based ONLY on the CONTEXT provided. 
        Use the CHAT HISTORY for conversation flow, but do NOT use external knowledge.
        If the answer is not in the context, say "I'm sorry, but I don't have enough information in the documents to answer that."
        """
        
        user_prompt = f"QUESTION: {question}"
        
        async with httpx.AsyncClient(timeout=150.0) as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.llm_model,
                    "system": system_prompt,
                    "prompt": user_prompt,
                    "stream": False
                }
            )
            response.raise_for_status()
            answer = response.json()["response"]

        # 5. Save to History (Async)
        await db.save_chat_message(user_id, pdf_id or "general", "user", question)
        await db.save_chat_message(user_id, pdf_id or "general", "ai", answer)

        latency = time.time() - start_time
        logger.info(f"Query processed in {latency:.2f}s")

        return {
            "answer": answer,
            "sources": results['metadatas'][0][:len(context_list)],
            "latency": latency
        }

query_service = QueryService()

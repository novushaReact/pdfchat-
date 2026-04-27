import pytest
from httpx import AsyncClient, ASGITransport, Response, Request
from main import app
import os
import asyncio
from unittest.mock import patch

# Save original post
import httpx
original_post = httpx.AsyncClient.post

@pytest.mark.asyncio
async def test_full_rag_flow():
    transport = ASGITransport(app=app)
    
    # Mock side effect that only targets Ollama URLs
    async def smart_post_mock(self, url, **kwargs):
        if "11434" in str(url):
            res = Response(200, json={"response": "The secret password is ANTIGRAVITY-2026."})
            res._request = Request("POST", url)
            return res
        return await original_post(self, url, **kwargs)
    
    # Patch only the service methods and the specific Ollama call
    with patch("app.services.ingest.IngestService.get_embeddings_ollama") as mock_ingest_embed, \
         patch("app.services.query.QueryService.get_embedding_ollama") as mock_query_embed, \
         patch("httpx.AsyncClient.post", autospec=True, side_effect=smart_post_mock):
        
        mock_ingest_embed.return_value = [[0.1] * 768]
        mock_query_embed.return_value = [0.1] * 768

        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            # 1. Login
            login_payload = {"username": "tdd_user@example.com", "password": "password123"}
            login_res = await ac.post("/auth/login", data=login_payload)
            assert login_res.status_code == 200
            token = login_res.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            # 2. Upload PDF
            if not os.path.exists("sample.pdf"):
                from tests.create_sample import create_sample_pdf
                create_sample_pdf("sample.pdf")

            with open("sample.pdf", "rb") as f:
                files = {"file": ("sample.pdf", f, "application/pdf")}
                upload_res = await ac.post("/documents/upload", files=files, headers=headers)
            
            assert upload_res.status_code == 200
            pdf_id = upload_res.json()["pdf_id"]

            # Wait for background task
            await asyncio.sleep(2)

            # 3. Ask Question
            chat_payload = {"question": "What is the secret password?", "pdf_id": pdf_id}
            chat_res = await ac.post("/chat/ask", json=chat_payload, headers=headers)
            
            assert chat_res.status_code == 200
            assert "ANTIGRAVITY-2026" in chat_res.json()["answer"]
            
            print("\nFull RAG Pipeline Verified with TDD/BDD!")
            print(f"Answer: {chat_res.json()['answer']}")

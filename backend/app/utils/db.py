from motor.motor_asyncio import AsyncIOMotorClient
from ..core.config import settings
from typing import Dict, Optional
from datetime import datetime

class MongoDB:
    def __init__(self):
        self.client = AsyncIOMotorClient(settings.MONGODB_URL)
        self.db = self.client.get_default_database()
        self.users = self.db.users

    async def get_user_by_email(self, email: str) -> Optional[Dict]:
        return await self.users.find_one({"email": email})

    async def create_user(self, user_dict: Dict):
        await self.users.insert_one(user_dict)

    async def save_chat_message(self, user_id: str, pdf_id: str, role: str, content: str):
        message = {
            "user_id": user_id,
            "pdf_id": pdf_id,
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow()
        }
        await self.db.chat_history.insert_one(message)

    async def get_chat_history(self, user_id: str, pdf_id: str, limit: int = 10):
        cursor = self.db.chat_history.find(
            {"user_id": user_id, "pdf_id": pdf_id}
        ).sort("timestamp", -1).limit(limit)
        history = await cursor.to_list(length=limit)
        return history[::-1] # Return in chronological order

db = MongoDB()

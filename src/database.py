# src/database.py
from pymongo import MongoClient
from datetime import datetime
import os
from bson import ObjectId

class Database:
    def __init__(self):
        uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/medicare_ai")
        self.client = MongoClient(uri)
        self.db = self.client.medicare_ai
        
        # Collections
        self.users = self.db.users
        self.conversations = self.db.conversations
        self.diagnostics = self.db.diagnostics
        self.appointments = self.db.appointments
        
        # Index pour performances
        self.conversations.create_index("session_id")
        self.conversations.create_index("created_at")
        self.diagnostics.create_index("conversation_id")

    def get_or_create_user(self, session_id, ip=None, user_agent=None):
        user = self.users.find_one({"session_id": session_id})
        if not user:
            user_data = {
                "session_id": session_id,
                "ip_address": ip,
                "user_agent": user_agent,
                "first_seen": datetime.utcnow(),
                "last_seen": datetime.utcnow(),
                "conversation_count": 1
            }
            result = self.users.insert_one(user_data)
            user = self.users.find_one({"_id": result.inserted_id})
        else:
            self.users.update_one(
                {"_id": user["_id"]},
                {"$set": {"last_seen": datetime.utcnow()}, "$inc": {"conversation_count": 1}}
            )
        return user

# LIGNE TRÈS IMPORTANTE À AJOUTER À LA FIN !
db = Database()
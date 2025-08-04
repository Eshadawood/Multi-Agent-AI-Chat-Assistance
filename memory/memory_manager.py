import os
import json
from datetime import datetime
from pymongo import MongoClient, ASCENDING
from dotenv import load_dotenv
load_dotenv()

class MemoryManager:
    def __init__(self, 
                 uri="mongodb://localhost:27017", 
                 db_name="agent_memory", 
                 json_dir="memory",
                 json_file_name="chat_history.json"):
        # MongoDB setup
        self.client = MongoClient(uri)
        self.db = self.client[db_name]
        self.coll = self.db["chat_history"]
        self.coll.create_index([("timestamp", ASCENDING)])

        # Setup JSON directory and file
        self.json_dir = json_dir
        self.json_file_path = os.path.join(self.json_dir, json_file_name)

        # Create folder if it doesn't exist
        if not os.path.exists(self.json_dir):
            os.makedirs(self.json_dir)
            print(f"Created directory: {self.json_dir}")

        # Create empty JSON file if it doesn't exist
        if not os.path.exists(self.json_file_path):
            with open(self.json_file_path, "w", encoding="utf-8") as f:
                json.dump([], f)
            print(f"Created JSON file: {self.json_file_path}")

    def add_interaction(self, task: str, query: str, response: str, session_id: str = None):
        # Prepare document for MongoDB
        doc = {
            "task": task,
            "query": query,
            "response": response,
            "timestamp": datetime.utcnow()
        }
        if session_id:
            doc["session_id"] = session_id
        self.coll.insert_one(doc)

        # Also append to JSON file
        interaction = {
            "task": task,
            "query": query,
            "response": response,
            "timestamp": datetime.utcnow().isoformat(),
        }
        if session_id:
            interaction["session_id"] = session_id

        try:
            with open(self.json_file_path, "r+", encoding="utf-8") as f:
                data = json.load(f)
                data.append(interaction)
                f.seek(0)
                json.dump(data, f, indent=4)
                f.truncate()
        except Exception as e:
            print(f"Error saving interaction to JSON file: {e}")

    def get_history(self, limit=10, session_id: str = None, reverse: bool = True):
        query = {}
        if session_id:
            query["session_id"] = session_id

        sort_order = -1 if reverse else 1  # latest first by default
        cursor = self.coll.find(query).sort("timestamp", sort_order).limit(limit)
        return list(cursor)

    def clear_history(self, session_id: str = None):
        query = {}
        if session_id:
            query["session_id"] = session_id
        self.coll.delete_many(query)

        # Also clear JSON file or remove session-specific entries
        if session_id:
            try:
                with open(self.json_file_path, "r+", encoding="utf-8") as f:
                    data = json.load(f)
                    data = [d for d in data if d.get("session_id") != session_id]
                    f.seek(0)
                    json.dump(data, f, indent=4)
                    f.truncate()
            except Exception as e:
                print(f"Error clearing history from JSON file: {e}")
        else:
            # Clear entire JSON file
            with open(self.json_file_path, "w", encoding="utf-8") as f:
                json.dump([], f)

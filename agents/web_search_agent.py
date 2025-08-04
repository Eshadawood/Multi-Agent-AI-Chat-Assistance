import os
import webbrowser
import urllib.parse
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores.mongodb_atlas import MongoDBAtlasVectorSearch
from langchain_tavily import TavilySearch
from langchain_core.documents import Document
from pymongo import MongoClient
from langchain_core.messages import HumanMessage

# Load environment variables
load_dotenv()

# Set Tavily and GROQ API Keys
os.environ["TAVILY_API_KEY"] = os.getenv("TAVILY_API_KEY")
if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY not set")


class SearchAgent:
    def __init__(self):
        # Load Embeddings
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

        # MongoDB Setup
        mongo_uri = os.getenv("MONGODB_ATLAS_URI")
        db_name = os.getenv("MONGODB_DB")
        collection_name = os.getenv("MONGODB_COLLECTION")

        if not mongo_uri or not db_name or not collection_name:
            raise ValueError("MongoDB environment variables are missing.")

        client = MongoClient(mongo_uri)
        db = client[db_name]
        collection = db[collection_name]

        self.vectorstore = MongoDBAtlasVectorSearch.from_texts(
            texts=[],
            embedding=self.embeddings,
            collection=collection,
            index_name="default-index"
        )

        self.web_search = TavilySearch()
        self.llm = ChatGroq(model_name="llama3-8b-8192")

    def detect_open_command(self, query: str):
        """Detects if user wants to open a site or search something."""
        query = query.lower().strip()

        known_sites = {
            "google": "https://www.google.com",
            "youtube": "https://www.youtube.com",
            "facebook": "https://www.facebook.com",
            "github": "https://www.github.com",
            "gmail": "https://mail.google.com",
            "chatgpt": "https://chat.openai.com",
        }

        for name, url in known_sites.items():
            if f"open {name}" in query or f"go to {name}" in query:
                return {"site": url, "search": None}

        # Check for "search" commands
        if "search" in query and "google" in query:
            search_term = query.split("search")[-1].strip()
            search_url = f"https://www.google.com/search?q={urllib.parse.quote(search_term)}"
            return {"site": search_url, "search": search_term}

        return None

    def fetch_web_docs(self, query: str):
        try:
            result = self.web_search.run(query)
            results_list = result.get("results", [])
            docs = [
                Document(page_content=r["content"], metadata={"title": r.get("title", "")})
                for r in results_list[:3] if "content" in r
            ]
            if docs:
                self.vectorstore.add_documents(docs)
            return docs
        except Exception as e:
            print(f"[⚠️ Tavily Error] {e}")
            return []

    def search_similar(self, query: str, k: int = 3):
        return self.vectorstore.similarity_search(query, k=k)

    def answer_query(self, query: str):
        # Step 1: Detect and open a command
        command = self.detect_open_command(query)
        if command:
            webbrowser.open(command["site"])
            if command["search"]:
                return f"🔍 Searching '{command['search']}' on Google..."
            else:
                return f"✅ Opening {command['site']} in your default browser..."

        # Step 2: Perform RAG-based answering
        self.fetch_web_docs(query)
        similar_docs = self.search_similar(query)
        context = "\n\n".join([doc.page_content for doc in similar_docs])

        prompt = f"""You are a smart AI assistant. Based on the following context, answer the user's query.

Context:
{context}

User Query: {query}

Answer:"""

        response = self.llm([HumanMessage(content=prompt)])
        return response.content


# For testing
if __name__ == "__main__":
    agent = SearchAgent()
    print(agent.answer_query("open google and search latest AI news"))

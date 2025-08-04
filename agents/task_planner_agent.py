import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from langchain_tavily import TavilySearch
from langchain.schema import Document

# Load environment variables from .env file
load_dotenv()

# Ensure GROQ API key is set
if not os.getenv("GROQ_API_KEY"):
    raise EnvironmentError("GROQ_API_KEY not set in environment variables")

class TaskPlannerAgent:
    def __init__(self):
        self.llm = ChatGroq(model_name="llama3-8b-8192")
        self.search_tool = TavilySearch()

        self.prompt = PromptTemplate.from_template("""
You are an AI task planner. Based on the user's request and the following real-world web context, break the request down into clear, actionable subtasks.

User Request:
{user_request}

Web Context:
{context}

Subtasks (list):
""")

    def retrieve_web_context(self, query: str, k: int = 3):
        results_dict = self.search_tool.run(query)
        results_list = results_dict.get("results", [])
        
        docs = []
        for r in results_list[:k]:
            if "content" in r:
                docs.append(Document(page_content=r["content"]))
        return docs

    def plan_tasks(self, user_request: str):
        # Step 1: Fetch documents from web
        docs = self.retrieve_web_context(user_request)
        context = "\n\n".join(d.page_content for d in docs) if docs else "No relevant context found."

        # Step 2: Format the prompt
        prompt_text = self.prompt.format(user_request=user_request, context=context)
        print(f"Prompt to model:\n{prompt_text}\n")

        # Step 3: Generate response
        resp = self.llm.invoke(prompt_text)
        print(f"Model response:\n{resp}")
        return resp.content

# Standalone test
if __name__ == "__main__":
    agent = TaskPlannerAgent()
    result = agent.plan_tasks("Plan a marketing campaign for an AI product launch")
    print("\nPlanned Tasks Output:\n", result)
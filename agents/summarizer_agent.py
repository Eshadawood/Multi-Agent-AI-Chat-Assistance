from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from langchain_tavily import TavilySearch
from langchain.schema import Document
from dotenv import load_dotenv
load_dotenv()

class SummarizerAgent:
    def __init__(self):
        self.llm = ChatGroq(model_name="llama3-8b-8192")
        self.prompt = PromptTemplate.from_template("""
        You are a summarizer. Summarize the following web content briefly and clearly:

        {content}
        """)
        self.search_tool = TavilySearch()  # Web-based RAG

    def retrieve_docs(self, query: str, k: int = 3):
        results = self.search_tool.run(query)
        results_list = results.get("results", [])
        if not isinstance(results_list, list):
            results_list = []
        docs = []
        for r in results_list[:k]:
            if "content" in r:
                docs.append(Document(page_content=r["content"]))
        return docs

    def summarize(self, topic: str):
        docs = self.retrieve_docs(topic)
        combined_content = "\n\n".join(d.page_content for d in docs)
        prompt_text = self.prompt.format(content=combined_content)
        response = self.llm.invoke(prompt_text)
        return response.content
    
if __name__ == "__main__":
    agent = SummarizerAgent()
    topic = "Climate change impact on agriculture"
    summary = agent.summarize(topic)
    print("🧠 Topic:", topic)
    print("📝 Summary:", summary)

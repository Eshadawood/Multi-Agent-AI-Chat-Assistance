from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from langchain_tavily import TavilySearch
from langchain.chains import LLMChain
from langchain.schema import Document
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage 

load_dotenv()

class QAAgent:
    def __init__(self):
        self.llm = ChatGroq(model_name="llama3-8b-8192")
        self.prompt = PromptTemplate.from_template("""
        You are a helpful assistant. Use only the provided context to answer the question.

        Context:
        {context}

        Question: {question}
        Answer in 8 to 9 concise lines only.
        """)

        self.search_tool = TavilySearch()  # Use Tavily to fetch real web data

    def retrieve_docs(self, query: str, k: int = 3):
        # Get top-k web search results using Tavily
        results = self.search_tool.run(query)

        # Ensure results is a list (Tavily returns a dict with key 'results')
        if isinstance(results, dict) and 'results' in results:
            results = results['results']

        docs = []
        for r in results[:k]:
            docs.append(Document(page_content=r['content']))
        return docs


    def answer(self, question: str):
        docs = self.retrieve_docs(question)
        context = "\n\n".join(d.page_content for d in docs)
        prompt_text = self.prompt.format(context=context, question=question)
        response = self.llm.invoke([HumanMessage(content=prompt_text)])
        return response.content

# Example usage
if __name__ == "__main__":
    agent = QAAgent()
    question = "What is the latest news about AI in healthcare?"
    answer = agent.answer(question)
    print("🧠 Question:", question)
    print("💬 Answer:", answer)
import sys
import os
import webbrowser
import re
from urllib.parse import urlparse, urlunparse

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

class BaseAgent:
    def __init__(self, qa_agent, web_search_agent, summarizer_agent, task_planner_agent):
        self.qa_agent = qa_agent
        self.web_search_agent = web_search_agent
        self.summarizer_agent = summarizer_agent
        self.task_planner_agent = task_planner_agent

    def route_task(self, task: str) -> str:
        task = task.lower().strip()

        if any(k in task for k in ["open google", "launch google"]):
            return "open_google"
        elif task.startswith("open "):   # "open " se shuru ho toh website open karni hai
            return "open_website"
        elif any(k in task for k in ["plan", "schedule", "create plan", "make plan", "arrange meeting", "set reminder"]):
            return "task_planner"
        elif any(k in task for k in ["summarize", "summary", "shorten", "summarization"]):
            return "summarizer"
        elif any(k in task for k in ["question", "search","answer", "qa", "respond", "reply", "explain", "what is", "who is", "define", "describe", "tell me about", "information", "about"]):
            return "qa"
        elif any(k in task for k in ["search", "look up", "find info", "fetch"]):
            return "search"
        else:
            question_words = ["who", "what", "when", "where", "why", "how"]
            if any(task.startswith(q) for q in question_words):
                return "qa"
            return "unknown"

    def sanitize_url(self, raw_url: str) -> str:
        # Unwanted chars remove karo
        cleaned = re.sub(r"[^\w\-\.\:/]", "", raw_url)

        # Agar http/https missing hai toh add karo
        if not cleaned.startswith(("http://", "https://")):
            cleaned = "https://" + cleaned

        parsed = urlparse(cleaned)
        netloc = parsed.netloc

        # Agar '.' nahi toh '.com' add karo
        if '.' not in netloc:
            netloc += ".com"

        final_url = urlunparse((
            parsed.scheme,
            netloc,
            parsed.path,
            parsed.params,
            parsed.query,
            parsed.fragment
        ))
        return final_url

    def get_response(self, query: str) -> str:
        route = self.route_task(query)

        if route == "unknown":
            return "❌ Sorry, I couldn’t understand the task. Please rephrase it."

        if route == "qa":
            return self.qa_agent.answer(query)
        elif route == "search":
            return self.web_search_agent.answer_query(query)
        elif route == "summarizer":
            return self.summarizer_agent.summarize(query)
        elif route == "task_planner":
            return self.task_planner_agent.plan_tasks(query)
        elif route == "open_google":
            webbrowser.open("https://www.google.com")
            return "Opened Google in your default browser."
        elif route == "open_website":
            raw_url = query[5:].strip()  # "open " ke baad wali string
            url = self.sanitize_url(raw_url)
            webbrowser.open(url)
            return f"Opened {url} in your default browser."
        else:
            return f"✅ Task identified: {route}. (No direct implementation yet.)"

# Example usage for testing only
if __name__ == "__main__":
    from agents.qa_agent import QAAgent
    from agents.web_search_agent import SearchAgent
    from agents.summarizer_agent import SummarizerAgent
    from agents.task_planner_agent import TaskPlannerAgent

    qa_agent = QAAgent()
    web_search_agent = SearchAgent()
    summarizer_agent = SummarizerAgent()
    task_planner_agent = TaskPlannerAgent()

    base_agent = BaseAgent(
        qa_agent=qa_agent,
        web_search_agent=web_search_agent,
        summarizer_agent=summarizer_agent,
        task_planner_agent=task_planner_agent
    )

    print(base_agent.get_response("open youtube"))
    print(base_agent.get_response("open chatgpt"))
    print(base_agent.get_response("open openai.com"))
    print(base_agent.get_response("What is AI?"))

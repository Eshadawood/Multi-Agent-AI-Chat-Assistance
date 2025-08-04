
import sys
import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import webbrowser
from typing import Optional

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.base_agent import BaseAgent
from agents.web_search_agent import SearchAgent
from agents.qa_agent import QAAgent
from agents.summarizer_agent import SummarizerAgent
from agents.task_planner_agent import TaskPlannerAgent
from memory.memory_manager import MemoryManager

router = APIRouter()

# Initialize agents
qa_agent = QAAgent()
web_search_agent = SearchAgent()
summarizer_agent = SummarizerAgent()
task_planner_agent = TaskPlannerAgent()

base = BaseAgent(
    qa_agent=qa_agent,
    web_search_agent=web_search_agent,
    summarizer_agent=summarizer_agent,
    task_planner_agent=task_planner_agent
)

memory = MemoryManager()

class TaskRequest(BaseModel):
    task: Optional[str] = None  # task can be optional, will route by query anyway
    query: str

class HistoryRequest(BaseModel):
    session_id: Optional[str] = None
    limit: Optional[int] = 10

@router.post("/agent/task")
async def handle_task(req: TaskRequest):
    task = (req.task or "").lower().strip()
    query = req.query.strip()

    # Agar task empty ya "base_agent" ho to BaseAgent se route karo
    if task in ["", "base_agent", "base agent"]:
        route = base.route_task(query)

        try:
            if route == "open_google":
                webbrowser.open("https://www.google.com")
                resp = "Opened Google in your default browser."

            elif route == "open_website":
                raw_url = query[5:].strip()
                url = base.sanitize_url(raw_url)
                webbrowser.open(url)
                resp = f"Opened {url} in your default browser."

            elif route == "search":
                resp = web_search_agent.answer_query(query)

            elif route == "summarizer":
                resp = summarizer_agent.summarize(query)

            elif route == "qa":
                resp = qa_agent.answer(query)

            elif route == "task_planner":
                resp = task_planner_agent.plan_tasks(query)

            else:
                resp = "❌ Sorry, I couldn’t understand the task. Please rephrase it."

            memory.add_interaction(route, query, resp if isinstance(resp, str) else str(resp))

            return {
                "task": route,
                "query": query,
                "response": resp
            }

        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # Agar explicit task diya ho to uske mutabiq route karo
    else:
        try:
            if task == "open_google":
                webbrowser.open("https://www.google.com")
                resp = "Opened Google in your default browser."

            elif task == "open_browser":
                if query.startswith("http://") or query.startswith("https://"):
                    webbrowser.open(query)
                    resp = f"Opened browser at {query}"
                else:
                    raise HTTPException(status_code=400, detail="Invalid URL. Provide full URL starting with http:// or https://")

            elif task == "search":
                resp = web_search_agent.answer_query(query)

            elif task == "summarizer":
                resp = summarizer_agent.summarize(query)

            elif task == "qa":
                resp = qa_agent.answer(query)

            elif task == "task_planner":
                resp = task_planner_agent.plan_tasks(query)

            else:
                raise HTTPException(status_code=400, detail=f"Task '{task}' not supported")

            memory.add_interaction(task, query, resp if isinstance(resp, str) else str(resp))

            return {
                "task": task,
                "query": query,
                "response": resp
            }

        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


@router.post("/agent/history")
async def get_history(req: HistoryRequest):
    try:
        history = memory.get_history(limit=req.limit, session_id=req.session_id)
        formatted_history = [
            {
                "task": h.get("task"),
                "query": h.get("query"),
                "response": h.get("response"),
                "timestamp": h.get("timestamp").isoformat() if h.get("timestamp") else None,
                "session_id": h.get("session_id", None)
            }
            for h in history
        ]
        return {"history": formatted_history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def root():
    return {"message": "Multi-Agent System API is running."} 
import uuid
import asyncio
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from api.models import ResearchRequest, TaskResponse, TaskStatusResponse, ResearchResultResponse
from graph.graph_builder import build_research_graph


app = FastAPI(title="MARA Research API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory dictionary to hold task status and results for MVP
TASKS = {}
graph = build_research_graph()

async def run_graph_background(task_id: str, query: str):
    TASKS[task_id] = {"status": "running", "result": None, "error": None}
    try:
        initial_state = {
            "query": query,
            "web_search_results": [],
            "document_results": [],
            "revision_count": 0
        }
        final_state = await graph.ainvoke(initial_state)
        TASKS[task_id]["status"] = "completed"
        TASKS[task_id]["result"] = final_state.get("final_answer", "No answer generated.")
    except Exception as e:
        TASKS[task_id]["status"] = "failed"
        TASKS[task_id]["error"] = str(e)

@app.post("/research", response_model=TaskResponse)
async def start_research(req: ResearchRequest, background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())
    background_tasks.add_task(run_graph_background, task_id, req.query)
    return TaskResponse(task_id=task_id)

@app.get("/status/{task_id}", response_model=TaskStatusResponse)
async def get_status(task_id: str):
    task_info = TASKS.get(task_id)
    if not task_info:
        raise HTTPException(status_code=404, detail="Task not found")
        
    return TaskStatusResponse(
        task_id=task_id,
        status=task_info["status"],
        error=task_info["error"]
    )

@app.get("/results/{task_id}", response_model=ResearchResultResponse)
async def get_results(task_id: str):
    task_info = TASKS.get(task_id)
    if not task_info:
        raise HTTPException(status_code=404, detail="Task not found")
        
    return ResearchResultResponse(
        task_id=task_id,
        status=task_info["status"],
        result=task_info.get("result")
    )

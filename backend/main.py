from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
import asyncio
import json
import uuid
from datetime import datetime
from playwright.async_api import async_playwright
from playwright.sync_api import sync_playwright
import time
import logging
import httpx

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="VNC Automation POC")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data Models
class Task(BaseModel):
    id: str
    name: str
    script: str
    status: str = "ready"

class ExecutionRequest(BaseModel):
    task_id: str
    headless: bool = False

# In-memory storage
sessions = {}
tasks = {
    "live-browser-test": {
        "id": "live-browser-test",
        "name": "Live Browser Test",
        "script": """
page.goto("https://www.google.com")
page.wait_for_timeout(2000)
search_box = page.locator('input[name="q"]')
search_box.fill("VNC automation POC test")
search_box.press("Enter")
page.wait_for_timeout(3000)
""",
        "status": "ready"
    },
    "data-entry-automation": {
        "id": "data-entry-automation",
        "name": "Data Entry Automation",
        "script": """
page.goto("https://www.wikipedia.org")
page.wait_for_timeout(2000)
search_box = page.locator('input[name="search"]')
search_box.fill("Automation testing")
search_box.press("Enter")
page.wait_for_timeout(3000)
""",
        "status": "ready"
    },
    "invoice-processing": {
        "id": "invoice-processing",
        "name": "Invoice Processing",
        "script": """
page.goto("https://github.com")
page.wait_for_timeout(2000)
search_button = page.locator('[data-target="qbsearch-input.inputButton"]')
search_button.click()
page.wait_for_timeout(1000)
search_input = page.locator('#query-builder-test')
search_input.fill("vnc automation")
search_input.press("Enter")
page.wait_for_timeout(3000)
""",
        "status": "ready"
    }
}

execution_status = {}

@app.get("/")
async def root():
    return {"message": "VNC Automation POC API", "status": "running"}

@app.get("/api/tasks")
async def get_tasks():
    return list(tasks.values())

@app.get("/api/tasks/{task_id}")
async def get_task(task_id: str):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks[task_id]

@app.post("/api/sessions")
async def create_session():
    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        "id": session_id,
        "created_at": datetime.utcnow().isoformat(),
        "vnc_url": "ws://localhost:6901",
        "vnc_password": "vncpassword"
    }
    return sessions[session_id]

@app.post("/api/execute")
async def execute_task(request: ExecutionRequest):
    task_id = request.task_id
    
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    execution_id = str(uuid.uuid4())
    execution_status[execution_id] = {
        "id": execution_id,
        "task_id": task_id,
        "status": "running",
        "started_at": datetime.utcnow().isoformat()
    }
    
    # Run automation in background
    asyncio.create_task(run_automation(execution_id, task_id, request.headless))
    
    return execution_status[execution_id]


async def run_automation(execution_id: str, task_id: str, headless: bool):
    try:
        async with async_playwright() as p:
            # First, get the WebSocket endpoint
            async with httpx.AsyncClient() as client:
                # Get the browser WebSocket endpoint
                response = await client.get("http://vnc-browser:9222/json/version")
                ws_endpoint = response.json()["webSocketDebuggerUrl"]
            
            # Connect to existing browser
            browser = await p.chromium.connect_over_cdp(ws_endpoint)
            
            # Create new context and page
            context = await browser.new_context(viewport={'width': 1920, 'height': 1080})
            page = await context.new_page()
            
            # Get task script
            task_script = tasks[task_id]["script"]
            
            # Parse and execute commands safely (instead of exec)
            lines = task_script.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line.startswith('page.goto'):
                    url = line.split('"')[1]
                    await page.goto(url)
                elif line.startswith('page.wait_for_timeout'):
                    timeout = int(line.split('(')[1].split(')')[0])
                    await page.wait_for_timeout(timeout)
                elif 'locator' in line and 'fill' in line:
                    selector = line.split('"')[1]
                    text = line.split('"')[3]
                    await page.locator(selector).fill(text)
                elif 'press' in line:
                    key = line.split('"')[1]
                    await page.keyboard.press(key)
            
            execution_status[execution_id]["status"] = "completed"
            execution_status[execution_id]["completed_at"] = datetime.utcnow().isoformat()
            
            await page.close()
            await context.close()
        
    except Exception as e:
        logger.error(f"Automation failed: {e}")
        execution_status[execution_id]["status"] = "failed"
        execution_status[execution_id]["error"] = str(e)


@app.get("/api/execution/{execution_id}")
async def get_execution_status(execution_id: str):
    if execution_id not in execution_status:
        raise HTTPException(status_code=404, detail="Execution not found")
    return execution_status[execution_id]

@app.websocket("/ws/vnc")
async def vnc_websocket(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            # Echo back for now - in production, proxy to VNC
            await websocket.send_text(f"VNC: {data}")
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")




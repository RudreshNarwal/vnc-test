from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
import asyncio
import json
import uuid
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import logging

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
driver.get("https://www.google.com")
time.sleep(2)
search_box = driver.find_element(By.NAME, "q")
search_box.send_keys("VNC automation POC test")
search_box.submit()
time.sleep(3)
""",
        "status": "ready"
    },
    "data-entry-automation": {
        "id": "data-entry-automation",
        "name": "Data Entry Automation",
        "script": """
driver.get("https://www.wikipedia.org")
time.sleep(2)
search_box = driver.find_element(By.NAME, "search")
search_box.send_keys("Automation testing")
search_box.submit()
time.sleep(3)
""",
        "status": "ready"
    },
    "invoice-processing": {
        "id": "invoice-processing",
        "name": "Invoice Processing",
        "script": """
driver.get("https://github.com")
time.sleep(2)
search_button = driver.find_element(By.CSS_SELECTOR, '[data-target="qbsearch-input.inputButton"]')
search_button.click()
time.sleep(1)
search_input = driver.find_element(By.CSS_SELECTOR, '#query-builder-test')
search_input.send_keys("vnc automation")
search_input.submit()
time.sleep(3)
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
        # Setup Chrome options
        options = webdriver.ChromeOptions()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        # For visible mode, rely on DISPLAY env in the VNC container
        if headless:
            options.add_argument('--headless=new')
        # Ensure correct Chromium binary inside container
        options.binary_location = '/usr/bin/chromium-browser'
        
        # Connect to remote Chrome in VNC container
        driver = webdriver.Remote(command_executor='http://vnc-browser:9515', options=options)
        
        # Execute the task script
        task_script = tasks[task_id]["script"]
        exec_globals = {
            'driver': driver,
            'By': By,
            'WebDriverWait': WebDriverWait,
            'EC': EC,
            'time': time
        }
        
        exec(task_script, exec_globals)
        
        execution_status[execution_id]["status"] = "completed"
        execution_status[execution_id]["completed_at"] = datetime.utcnow().isoformat()
        
        driver.quit()
        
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




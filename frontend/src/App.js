import React, { useState, useEffect } from 'react';
import { Play, Square, Plus, Upload, Monitor, CheckCircle2, Clock, Search, Edit2 } from 'lucide-react';
import axios from 'axios';
import './App.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
const VNC_URL = process.env.REACT_APP_VNC_URL || 'http://localhost:6901';

function App() {
  const [selectedTask, setSelectedTask] = useState('live-browser-test');
  const [isRunning, setIsRunning] = useState(false);
  const [session, setSession] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [executionId, setExecutionId] = useState(null);
  const [vncFrame, setVncFrame] = useState(false);

  useEffect(() => {
    fetchTasks();
    createSession();
  }, []);

  const fetchTasks = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/tasks`);
      setTasks(response.data);
    } catch (error) {
      console.error('Failed to fetch tasks:', error);
    }
  };

  const createSession = async () => {
    try {
      const response = await axios.post(`${API_URL}/api/sessions`);
      setSession(response.data);
    } catch (error) {
      console.error('Failed to create session:', error);
    }
  };

  const executeTask = async () => {
    if (!selectedTask) return;
    
    setIsRunning(true);
    setVncFrame(true);
    
    try {
      const response = await axios.post(`${API_URL}/api/execute`, {
        task_id: selectedTask,
        headless: false
      });
      
      setExecutionId(response.data.id);
      
      // Poll for status
      const interval = setInterval(async () => {
        const statusResponse = await axios.get(`${API_URL}/api/execution/${response.data.id}`);
        if (statusResponse.data.status !== 'running') {
          clearInterval(interval);
          setIsRunning(false);
        }
      }, 1000);
      
    } catch (error) {
      console.error('Failed to execute task:', error);
      setIsRunning(false);
    }
  };

  const stopExecution = () => {
    setIsRunning(false);
    setVncFrame(false);
  };

  const currentTask = tasks.find(t => t.id === selectedTask) || {};

  const automationSteps = {
    'live-browser-test': [
      { id: 1, description: 'Navigate to Google', completed: false },
      { id: 2, description: 'Enter search query', completed: false },
      { id: 3, description: 'Submit search', completed: false },
      { id: 4, description: 'Wait for results', completed: false }
    ],
    'data-entry-automation': [
      { id: 1, description: 'Navigate to Wikipedia', completed: false },
      { id: 2, description: 'Enter search term', completed: false },
      { id: 3, description: 'Submit search', completed: false },
      { id: 4, description: 'Process results', completed: false }
    ],
    'invoice-processing': [
      { id: 1, description: 'Navigate to GitHub', completed: false },
      { id: 2, description: 'Open search', completed: false },
      { id: 3, description: 'Enter search query', completed: false },
      { id: 4, description: 'View results', completed: false }
    ]
  };

  const steps = automationSteps[selectedTask] || [];

  return (
    <div className="app">
      {/* Sidebar */}
      <div className="sidebar">
        <div className="sidebar-header">
          <h1>Automation Tasks</h1>
          <button className="btn-add"><Plus size={20} /></button>
        </div>
        
        <div className="search-box">
          <Search size={16} />
          <input type="text" placeholder="Search tasks..." />
        </div>

        <select className="filter-select">
          <option>All Tasks</option>
        </select>

        <div className="task-list">
          {tasks.map(task => (
            <div
              key={task.id}
              className={`task-item ${selectedTask === task.id ? 'selected' : ''}`}
              onClick={() => setSelectedTask(task.id)}
            >
              <div className="task-header">
                <span className="task-name">{task.name}</span>
                <Clock size={14} />
              </div>
              <p className="task-description">Automated browser testing workflow</p>
            </div>
          ))}
        </div>
      </div>

      {/* Main Content */}
      <div className="main-content">
        <div className="content-panel">
          <div className="panel-header">
            <div>
              <h2>{currentTask.name || 'Select a task'}</h2>
              <p className="last-run">Last run: Just now</p>
            </div>
            <div className="action-buttons">
              {!isRunning ? (
                <button className="btn-run" onClick={executeTask}>
                  <Play size={16} /> Running
                </button>
              ) : (
                <button className="btn-stop" onClick={stopExecution}>
                  <Square size={16} /> Stop
                </button>
              )}
            </div>
          </div>

          {/* Prerequisites */}
          <div className="card">
            <div className="card-header">
              <h3>Prerequisites</h3>
              <button className="btn-icon"><Plus size={16} /></button>
            </div>
            <div className="upload-area">
              <Upload size={32} />
              <p>Drop your files here, or <span className="link">browse</span></p>
              <p className="hint">Supports: .xlsx, .xls, .csv</p>
            </div>
          </div>

          {/* Automation Steps */}
          <div className="card">
            <div className="card-header">
              <h3>Automation Steps</h3>
              <button className="btn-edit">
                <Edit2 size={14} /> Edit Steps
              </button>
            </div>
            <div className="steps-list">
              {steps.map((step, index) => (
                <div key={step.id} className="step-item">
                  <span className="step-number">{index + 1}</span>
                  <div className="step-content">
                    <p>{step.description}</p>
                  </div>
                  {isRunning && <Clock size={16} className="step-status" />}
                </div>
              ))}
            </div>
          </div>

          {/* Run Settings */}
          <div className="card">
            <h3>Run Settings</h3>
            <div className="settings">
              <label>
                <input type="checkbox" /> Headless mode
              </label>
              <label>
                <input type="checkbox" defaultChecked /> Take screenshots
              </label>
              <div className="setting-group">
                <label>Timeout (seconds)</label>
                <input type="number" defaultValue="30" />
              </div>
            </div>
          </div>
        </div>

        {/* Browser Viewport */}
        <div className="viewport-panel">
          <div className="browser-window">
            <div className="browser-header">
              <div className="browser-controls">
                <span className="dot red"></span>
                <span className="dot yellow"></span>
                <span className="dot green"></span>
              </div>
              <div className="url-bar">about:blank</div>
            </div>
            <div className="browser-content">
              {vncFrame ? (
                <iframe
                  src={`${VNC_URL}/vnc.html?autoconnect=true&password=vncpassword`}
                  title="VNC Display"
                  style={{ width: '100%', height: '100%', border: 'none' }}
                  allow="clipboard-read; clipboard-write"
                />
              ) : (
                <div className="placeholder">
                  <Monitor size={64} />
                  <h3>Browser Viewport</h3>
                  <p>The live browser session will appear here when you run an automation.</p>
                  <div className="placeholder-buttons">
                    <button>Click to interact</button>
                    <button>Live view</button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;




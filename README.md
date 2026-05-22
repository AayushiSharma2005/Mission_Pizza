# 🍕 Mission Pizza: Multi-Agent AI Ordering & Delivery System

An end-to-end agentic coordination framework that translates natural language orders into active transactions, schedules calendar allocations, and streams logs to a premium web dashboard.

Built using **Python**, **Flask**, **Model Context Protocol (MCP)**, and the **Anthropic Claude API**.

---

## 🧠 What is Model Context Protocol (MCP)?

> **Think of MCP as a USB-C port for AI Agents.** 🔌
> 
> * **The Old Way**: To connect an AI agent to a pizza database, a calendar, or an email service, you had to write custom, ad-hoc integration code for each separate service.
> * **The MCP Way**: The service (e.g., our Pizza API) exposes its capabilities in a standardized format (the "USB port"). The AI Agent simply plugs in and instantly understands how to interact with the database and execute tools—zero custom glue code required.
>
> In this project, we automatically convert our standard OpenAPI endpoints into an **MCP "USB port"**, allowing any compatible AI agent to plug in and immediately start placing orders.

---
Demo Video
https://drive.google.com/file/d/1yE6RhLiqBzlufIezyAHHOStUoAkn1uri/view?usp=sharing

## 🚀 Key Features

* **💬 Natural Language Processing (NLP)**: Order using raw conversational text (e.g., *"Can I get 2 medium pepperoni pizzas delivered to 456 Oak Avenue?"*).
* **🤖 Multi-Agent Orchestration**:
  * **🍕 Ordering Agent**: Analyzes user requests, looks up menu prices, and places orders via the generated MCP toolset.
  * **📅 Scheduling Agent**: Computes preparation offsets, matches availability on a calendar, and books delivery windows.
* **⚡ Auto OpenAPI-to-MCP Generator**: Ingests your `pizza_openapi.json` spec and automatically compiles it into executable MCP server tools on startup.
* **🖥️ Premium Glassmorphic Web Dashboard**:
  * 📡 Real-time streaming log simulation showing the step-by-step thinking of the agents.
  * 📊 Visual status tracker showing order stage progression (Placed $\rightarrow$ Prep $\rightarrow$ Baking $\rightarrow$ Ready).
  * 🗓️ Interactive time-slot grid displaying delivery bookings.
* **🧪 Zero-Setup Mock Sandbox Mode**: Includes an automated fallback simulator (`MockAnthropic`) allowing you to run, test, and view the entire system locally without requiring an active Anthropic API key.

---

## 🛠️ Tech Stack
* **🐍 Backend**: Python 3.10+, Flask
* **🤖 AI Orchestration**: Anthropic SDK (with fallback mock client)
* **🎨 Frontend**: HTML5, Vanilla CSS3 (Glassmorphism, custom layout), Vanilla JavaScript

---

## 📁 Repository Directory Structure

```text
mission_pizza/
├── static/                   # Frontend assets
│   ├── images/               # High-quality pizza food photography
│   ├── index.html            # Dashboard layout HTML
│   ├── style.css             # Glassmorphic dark-theme styles
│   └── app.js                # Event handlers, API polling, log animations
├── requirements.txt          # Python dependency list
├── README.md                 # System overview and run guide
├── TECHNICAL_DOCUMENT.md     # Architecture choices and design assumptions
├── main.py                   # E2E terminal-based execution orchestrator
├── pizza_backend.py          # Flask HTTP Web Server & database
├── openapi_to_mcp.py         # OpenAPI spec compiler to MCP schema
├── pizza_coordinator.py      # Orchestrator linking Ordering & Scheduling agents
├── pizza_ordering_agent.py   # Agent responsible for ordering transactions
├── pizza_scheduling_agent.py # Agent responsible for calendar delivery scheduling
├── mock_llm.py               # Local simulated LLM class
├── pizza_openapi.json        # The Open API pizza system specifications
└── pizza_mcp_server.py       # Compiled MCP tools server code
```

---

## 💻 Installation & Setup

1. **Clone this repository**:
   ```bash
   git clone https://github.com/your-username/mission-pizza.git
   cd mission-pizza
   ```

2. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **(Optional) Add your API Key**:
   To run with real Claude models, set your Anthropic key:
   * **Windows (PowerShell)**:
     ```powershell
     $env:ANTHROPIC_API_KEY="your-api-key-here"
     ```
   * **Linux/macOS**:
     ```bash
     export ANTHROPIC_API_KEY="your-api-key-here"
     ```
   * *If skipped, the system will automatically run in local Mock Mode.*

---

## ⚡ How to Run

### Option A: The Web Dashboard (Recommended) 🖥️
Launch the Flask backend and access the visualization dashboard:
```bash
python pizza_backend.py
```
Open your browser and navigate to:
**`http://localhost:8000`**

### Option B: The CLI Simulation 📟
Execute a pre-coded order workflow through the terminal:
```bash
python main.py
```
This runs the agents end-to-end, prints colorized console step logs, and exports a final execution report to `workflow_report.json`.

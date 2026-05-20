# Technical Document - Mission Pizza System Architecture

This document details the architectural choices, design assumptions, and ambiguity resolutions for the AI-Ready Pizza Ordering System.

---

## 🏗️ System Architecture & Workflow

The system is designed with a decoupled, modular architecture consisting of four key layers:

```mermaid
graph TD
    UI[Web UI / HTML5 CSS JS] <--> API[Flask Backend / pizza_backend.py]
    API <--> Coord[Orchestration Coordinator / pizza_coordinator.py]
    Coord <--> OrdAgent[Ordering Agent / pizza_ordering_agent.py]
    Coord <--> SchAgent[Scheduling Agent / pizza_scheduling_agent.py]
    OrdAgent <--> MCPServer[Generated MCP Server / pizza_mcp_server.py]
    SchAgent <--> CalAPI[Calendar Scheduling Tools]
```

### 1. The OpenAPI-to-MCP Compiler (`openapi_to_mcp.py`)
* **Role**: Ingests `pizza_openapi.json` and compiles it into an executable Model Context Protocol (MCP) server `pizza_mcp_server.py`.
* **Details**: It translates HTTP methods, parameters, and input schemas from the OpenAPI specification into structured tool schemas, outputting clean Python code. Double-quote strings inside descriptions are serialized via JSON serialization to avoid code injection or syntax crashes.

### 2. Multi-Agent Orchestration & A2A (`pizza_coordinator.py`)
* **Role**: Functions as the Agent-to-Agent (A2A) coordinator.
* **Information Flow**:
  1. The user inputs a natural language prompt via the Web UI or CLI.
  2. The **Ordering Agent** retrieves tool descriptions from the generated MCP server, formats them for the LLM, places the order via the `placeOrder` tool, and stores the order object (ID, pizza name, size, quantity).
  3. The coordinator intercepts the order object and transfers it directly to the **Scheduling Agent**.
  4. The **Scheduling Agent** queries calendar times, validates slot availability, books the delivery slot, and schedules confirmation alerts.

### 3. Real-Time Log Streaming Control
* **Role**: Connects backend reasoning directly to the frontend.
* **Details**: Inside `pizza_backend.py`, standard output (`sys.stdout`) is intercepted using a StringIO buffer during workflow execution. All console logging (`print()`) is sent back inside the API response and typed out line-by-line in the dashboard console.

---

## 🔍 Addressing Ambiguities & Design Decisions

### 1. Agent-to-Agent (A2A) Communication Protocol
* **Ambiguity**: The spec leaves the mechanism of agent communication open-ended.
* **Resolution**: We implemented a mediator-pattern **Orchestration Coordinator**. Rather than agents making direct sockets/network requests to one another, they communicate via shared context variables in the coordinator module, which mirrors real-world production setups (like LangGraph or Semantic Kernel orchestration).

### 2. External Calendar Selection
* **Ambiguity**: Choice of external scheduling tool is left open.
* **Resolution**: Built a calendar allocation manager into the scheduling agent. The agent accesses slot availability (`check_calendar_availability`), calculates buffers (`suggest_delivery_window`), books times (`schedule_delivery`), and fires notifications.

### 3. Local Offline Evaluation (Mock Mode)
* **Ambiguity**: How to evaluate the project without requiring API keys or incurring costs.
* **Resolution**: Implemented a standalone mock LLM interpreter `mock_llm.py` that intercepts model calls when the `ANTHROPIC_API_KEY` is absent. It parses keywords and regular expressions to simulate the multi-turn agent tool-calling pipeline, ensuring anyone can test the system instantly.

---

## 🔒 Security & Scalability Considerations

* **Decoupled Backend**: The Flask server functions independently. In a production system, this REST API can be replaced with a live database-backed API gateway without modifying the agents.
* **Threaded Flask Server**: Enabled `threaded=True` in Flask startup so that agent HTTP requests do not block backend route execution, avoiding potential deadlocks during local testing.

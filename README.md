# Autonomous AI Agent

A stateful, autonomous AI agent built in Python. It uses a Planner-Executor-Reflector-Summariser (PERS) cognitive cycle to break down complex goals, execute tasks using a flexible tool system, and consolidate learnings into a persistent knowledge base.

## ✨ Core Architecture

This agent operates on a **Planner-Executor-Reflector-Summariser (PERS)** cognitive cycle. This architecture allows the agent to tackle complex, multi-step projects autonomously.

1.  **PLAN:** The **Planner** agent receives a high-level goal and creates a detailed, step-by-step plan. It reviews the existing knowledge base and feedback from previous steps to continuously refine the plan.
2.  **EXECUTE:** The **Executor** agent takes a single task from the plan and executes it, either by generating text/code directly or by using a registered tool (e.g., web search, file reading).
3.  **REFLECT:** The **Reflector** agent evaluates the output of the execution. It determines if the task was successful, if it needs revision, or if it failed and requires a complete re-planning.
4.  **SUMMARISE:** The **Summariser** agent creates a concise, one-sentence summary of the task's outcome, which is then appended to the project's central knowledge base.

This loop continues until all tasks in the plan are completed.

### Visual Flow

```mermaid
graph TD
    subgraph Controller
        A[Start: User Goal] --> B{Planner};
        B -- Task List --> C[State: Task List];
        C -- Next Task --> D{Executor};
        D -- Action/Output --> E[Execute Tool];
        E -- Result --> F[State: Output File];
        F -- Task & Result --> G{Reflector};
        G -- Evaluation --> H{Decision};
        H -- "Update Plan" --> B;
        H -- "Continue" --> I{Summariser};
        I -- Summary --> J[State: Knowledge Base];
        J --> B;
        H -- "Finish" --> K[End: Final Output];
    end

    style B fill:#cde4ff
    style D fill:#d2ffc6
    style G fill:#ffdfc6
    style I fill:#f5d1ff
```

## 🚀 Features

-   **Stateful & Persistent:** Each project is self-contained in its own directory, including its task list, outputs, and a persistent knowledge base.
-   **Autonomous Operation:** Capable of running complex, multi-step tasks from start to finish with minimal human intervention.
-   **Self-Correction:** The reflection and planning loop allows the agent to learn from mistakes and dynamically adapt its plan.
-   **Extensible Tool System:** Easily add new tools to the `tools` directory to expand the agent's capabilities.
-   **Knowledge Consolidation:** A dedicated summariser agent ensures the knowledge base remains a clean and useful context for future decisions.

## 📂 Project Structure

```
/
├── .gitignore
├── design/                 # Design documents and principles
├── my_ai_agent/
│   ├── agents/             # Contains the core Planner, Executor, Reflector, Summariser agents
│   ├── llm/                # Wrappers for different LLM APIs (e.g., Gemini)
│   ├── tools/              # Extensible tools the agent can use
│   ├── projects/           # Each sub-directory is a self-contained project run
│   ├── .env                # API keys and secrets (MUST be created locally)
│   ├── config.py           # Main configuration for models, retries, etc.
│   └── main.py             # Main entry point to run the agent
└── README.md
```

## 🛠️ Setup & Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd AIrunner
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install dependencies:**
    *(Note: A `requirements.txt` file is needed. I can generate this for you.)*
    ```bash
    pip install -r requirements.txt
    ```

4.  **Create the environment file:**
    Create a file named `.env` in the `my_ai_agent` directory and add your API keys:
    ```ini
    GEMINI_API_KEY="your_gemini_api_key"
    GOOGLE_API_KEY="your_google_api_key_for_search"
    CSE_ID="your_google_custom_search_engine_id"
    ```

## ▶️ How to Run

To start the agent, run the main script and provide a high-level goal when prompted:

```bash
python my_ai_agent/main.py
```

The agent will then create a new project directory and begin executing its plan. You can monitor the progress in the console and in the `run.log` file within the project directory.

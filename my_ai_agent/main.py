# main.py
import os
import json
import uuid
import logging
import config
from datetime import datetime

# --- Core Components Imports ---
from llm.gemini_llm import GeminiWrapper
from tools.tool_registry import ToolRegistry
from agents.planner import PlannerAgent
from agents.executor import ExecutorAgent
from agents.reflector import ReflectorAgent
from agents.summariser import SummariserAgent
from procedures.autonomous_procedure import AutonomousProcedure

# --- Setup Functions ---
def initialize_project(goal: str) -> str:
    """Creates a new project directory and initializes all necessary files."""
    project_id = f"project_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{str(uuid.uuid4())[:8]}"
    project_path = os.path.join(config.PROJECTS_BASE_DIR, project_id)
    
    # Create all necessary subdirectories
    os.makedirs(os.path.join(project_path, config.KNOWLEDGE_BASE_DIR), exist_ok=True)
    os.makedirs(os.path.join(project_path, config.OUTPUTS_DIR), exist_ok=True)
    os.makedirs(os.path.join(project_path, config.MATERIALS_DIR), exist_ok=True)

    # Create the main project state file
    project_state = {
        "project_id": project_id,
        "overall_goal": goal,
        "status": "in_progress",
        "created_at": datetime.now().isoformat(),
    }
    state_filepath = os.path.join(project_path, "project_state.json")
    with open(state_filepath, "w", encoding="utf-8") as f:
        json.dump(project_state, f, indent=2, ensure_ascii=False)

    # Create the initial knowledge base file
    summary_filepath = os.path.join(project_path, config.KNOWLEDGE_BASE_DIR, config.KNOWLEDGE_FILENAME)
    with open(summary_filepath, "w", encoding="utf-8") as f:
        f.write(f"# Knowledge Base for: {goal}\n\nThis file will accumulate knowledge as the project progresses.\n")

    logging.info(f"Project initialized at: {project_path}")
    return project_path

def setup_logging(project_path: str):
    """Sets up logging to file and console for the project."""
    log_filepath = os.path.join(project_path, config.LOG_FILENAME)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
        handlers=[
            logging.FileHandler(log_filepath, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

# --- Main Application Entry Point ---
def main():
    """Main function to run the AI agent."""
    try:
        # 1. Get the user's goal
        goal = input("Please state your overall goal: ")

        # 2. Set up the project environment
        project_path = initialize_project(goal)
        setup_logging(project_path)

        # 3. Initialize core components
        logging.info("Initializing core components...")
        llm_client = GeminiWrapper()
        tool_registry = ToolRegistry(project_path=project_path)
        agents = {
            "planner": PlannerAgent(llm=llm_client, default_model_name=config.SMART_MODEL, tool_registry=tool_registry),
            "executor": ExecutorAgent(llm=llm_client, default_model_name=config.FAST_MODEL, tool_registry=tool_registry),
            "reflector": ReflectorAgent(llm=llm_client, default_model_name=config.FAST_MODEL, tool_registry=tool_registry),
            "summariser": SummariserAgent(llm=llm_client, default_model_name=config.FAST_MODEL, tool_registry=tool_registry)
        }
        logging.info("All components initialized successfully.")

        # 4. Instantiate and run the procedure
        procedure = AutonomousProcedure(project_path, tool_registry, agents)
        procedure.run(goal)

        logging.info(f"Procedure for goal '{goal}' has finished.")

    except Exception as e:
        logging.critical(f"A critical error occurred in the main application: {e}", exc_info=True)

if __name__ == "__main__":
    main()

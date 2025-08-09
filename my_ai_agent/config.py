# config.py

# Fast, cost-effective model for routine tasks (planning, simple tool selection, etc.)
FAST_MODEL = "gemini-2.5-flash-lite" # 安定版エイリアスを引き続き推奨

# High-performance model for complex tasks (deep analysis, final report generation)
SMART_MODEL = "gemini-2.5-pro"   # 安定版エイリアスを引き続き推奨

# Time to wait in seconds after hitting an API rate limit before retrying
API_RETRY_WAIT_SECONDS = 60

# === Agent Control Parameters ===
# Maximum number of loops the main controller will run to prevent infinite execution
MAX_CONTROLLER_LOOPS = 300

# Maximum number of times an agent's internal self-correction loop will run
MAX_AGENT_RETRIES = 3

# === Project Directory Structure ===
# Name of the root directory where all project folders are stored
PROJECTS_BASE_DIR = "projects"

# Subdirectory names used within each project folder
KNOWLEDGE_BASE_DIR = "knowledge_base"
MATERIALS_DIR = "materials"
OUTPUTS_DIR = "outputs"

# Filenames for common project files
LOG_FILENAME = "run.log"
KNOWLEDGE_FILENAME = "summary.md"


# === Tool Configuration ===
# Default number of results for the web search tool
WEB_SEARCH_NUM_RESULTS = 5
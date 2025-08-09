# my_ai_agent/procedures/base_procedure.py
from abc import ABC, abstractmethod

class BaseProcedure(ABC):
    """
    An abstract base class that defines the common interface for all procedures.
    A procedure is a sequence of steps to achieve a goal.
    """
    def __init__(self, project_path, tool_registry, agents):
        """
        Initializes the procedure with the necessary components.

        Args:
            project_path (str): The absolute path to the current project directory.
            tool_registry (ToolRegistry): An instance of the tool registry.
            agents (dict): A dictionary containing initialized agent instances (e.g., "planner", "executor").
        """
        self.project_path = project_path
        self.tool_registry = tool_registry
        self.agents = agents

    @abstractmethod
    def run(self, goal: str):
        """
        The main entry point to start the procedure. This method must be
        implemented by all concrete procedure classes.
        """
        pass

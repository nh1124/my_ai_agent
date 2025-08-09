# agents/executor.py

import json
import logging
import config
import tools.tool_registry as tool_registry
from .base_agent import BaseAgent

class ExecutorAgent(BaseAgent):
    """
    Executes a single, text-based reasoning task. This agent does not call tools.
    Its purpose is to analyze information, generate content, or produce insights.
    """
    def __init__(self, llm, default_model_name: str, tool_registry: tool_registry.ToolRegistry):
        super().__init__(llm=llm, tool_registry=tool_registry, default_model_name=default_model_name)
        self.prompt_template = """
            # ROLE
            You are an expert assistant focused on executing a single, well-defined task that requires reasoning and text generation. You do not have access to tools.

            # TASK TO EXECUTE
            Perform the following task:
            {{ "description": "{task_description}" }}

            # CONTEXT FROM PREVIOUS TASKS
            The following information was gathered from previous, related tasks:
            {context_from_dependencies}

            # CURRENT KNOWLEDGE BASE
            Here is the summary of all knowledge gathered so far in this project. Use this as your primary source of truth:
            {knowledge_context}

            # INSTRUCTIONS
            1.  Focus solely on achieving the goal described in the `TASK TO EXECUTE`.
            2.  Your output must be the direct result of the task (e.g., the summary, the analysis, the report section).
            3.  Do NOT output anything other than the generated text. No apologies, explanations, or conversational filler.

            # EXECUTION RESULT:
        """

    def _construct_prompt(self, task: dict, context: str, knowledge_context: str) -> str:
        """Constructs the prompt for the executor agent."""
        return self.prompt_template.format(
            task_description=task['description'],
            context_from_dependencies=context or "No context from previous tasks.",
            knowledge_context=knowledge_context or "The knowledge base is currently empty.",
        )

    def _parse_response(self, text: str) -> str:
        """Parses the response from the LLM."""
        return text.strip()

    def _validate_output(self, output) -> bool:
        """Validates that the output is a non-empty string."""
        return isinstance(output, str) and len(output) > 0
    
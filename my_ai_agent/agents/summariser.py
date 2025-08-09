# agents/summarizer.py
import logging
import tools.tool_registry as tool_registry
from .base_agent import BaseAgent
from llm.base_llm import LLMWrapper

class SummariserAgent(BaseAgent):
    """
    タスクの実行結果を要約し、ナレッジベースに記録するための1行のサマリーを生成する専門エージェント。
    """
    def __init__(self, llm, default_model_name: str, tool_registry: tool_registry.ToolRegistry):
        super().__init__(llm=llm, tool_registry=tool_registry, default_model_name=default_model_name)
        self.prompt_template = """
            # ROLE
            You are a concise archivist. Your sole purpose is to summarise the result of a single task into a brief, one-sentence bullet point for a knowledge base.

            # TASK EXECUTION LOG
            - Task Description: {task_description}
            - Result: {result}
            - Reflection: {reflection_evaluation}
            - Status: {status}

            # INSTRUCTIONS
            - Based on the log above, create a single, concise bullet point (`- ...`) that summarizes the key finding or outcome.
            - The summary must be self-contained and understandable on its own.
            - Focus on the conclusion, not the process. For example, instead of "- I searched for the URL and found it," write "- The official URL for the lab is '...'. "
            - If the task failed, summarize what went wrong. For example, "- Failed to find alumni information via web search as results were irrelevant."
            - Your response must be ONLY the single bullet point summary.

            # SUMMARY BULLET POINT:
            """

    def _construct_prompt(self, task: dict, result: str, reflection: dict, knowledge_context: str) -> str:
        """Constructs the prompt for the summarizer."""
        # NOTE: We accept knowledge_context to prevent errors, but we don't use it in the prompt
        # to keep the summarizer focused on the immediate task result.
        return self.prompt_template.format(
            task_description=task.get('description', 'N/A'),
            result=str(result)[:500],
            reflection_evaluation=reflection.get('evaluation', 'N/A'),
            status=reflection.get('status', 'N/A')
        )

    def _parse_response(self, text: str) -> str:
        return text.strip()

    def _validate_output(self, output) -> bool:
        return isinstance(output, str) and len(output) > 0 and output.startswith('-')
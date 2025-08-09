# agents/planner.py

import os
import json
import logging
import tools.tool_registry as tool_registry
from .base_agent import BaseAgent # BaseAgentをインポート

class PlannerAgent(BaseAgent):
    """
    計画の立案と修正を担当するエージェント。
    """
    def __init__(self, llm, default_model_name: str, tool_registry: tool_registry.ToolRegistry):
        super().__init__(llm=llm, tool_registry=tool_registry, default_model_name=default_model_name)
        self.prompt_template = """
            # ROLE
            You are a master project planner. Your job is to create a detailed, step-by-step plan to achieve a complex goal.

            # GOAL
            The overall objective is: {overall_goal}

            # CONTEXT
            Use the following information to create or update the plan:

            ## CURRENT TASK LIST
            This is the current state of the plan. Review it and decide what to do next.
            {current_task_list_json}

            ## REFLECTOR'S FEEDBACK
            This is feedback on the last executed task. If a task failed, you MUST revise the plan to fix the issue.
            {reflector_feedback}

            ## CURRENT KNOWLEDGE BASE
            This is the summary of all information gathered so far. Use it to make informed decisions and avoid repeating work.
            {knowledge_context}

            # YOUR RESPONSIBILITY
            Your sole output is a complete, updated task list in JSON format. For each task, you must decide if it can be accomplished by a specific tool or if it requires general reasoning.

            # AVAILABLE TOOLS
            {available_tools}

            # INSTRUCTIONS
            1.  **Tool or Reasoning**: For each task, you MUST set the `tool_to_use` field.
                - If the task can be done with a tool, set `tool_to_use` to the tool's name (e.g., "web_search") and provide its parameters in `tool_parameters`.
                - If the task requires analysis, summarization, or content generation, set `tool_to_use` to `null`. This will delegate the task to a general reasoning agent.
            2.  **JSON Only**: Your entire output must be ONLY the JSON array for the task list. Do not include any other text, explanations, or markdown.
            3.  **Dependencies**: Accurately set the `dependencies` array for each task.
            4.  **Final Task**: The plan must end with a task that consolidates all outputs into a final report or answer.

            # OUTPUT FORMAT EXAMPLE
            ```json
            [
              {{
                "task_id": "task_001",
                "description": "Search for the official website of the research lab.",
                "dependencies": [],
                "status": "pending",
                "output_file": "./outputs/task_001_search_results.json",
                "tool_to_use": "web_search",
                "tool_parameters": {{ "query": "KU Leuven Light & Lighting Laboratory official website" }}
              }},
              {{
                "task_id": "task_002",
                "description": "Summarize the key findings from the search results.",
                "dependencies": ["task_001"],
                "status": "pending",
                "output_file": "./outputs/task_002_summary.txt",
                "tool_to_use": null,
                "tool_parameters": {{}}
              }}
            ]
            ```
        """

    def _construct_prompt(self, goal: str, knowledge_context: str, task_list_json: str = "[]", feedback: str = "") -> str:
        """プランナー用のプロンプトを構築する。"""
        tool_descriptions = self.tool_registry.get_tool_descriptions()
        return self.prompt_template.format(
            overall_goal=goal,
            current_task_list_json=task_list_json,
            reflector_feedback=feedback or "No feedback yet.",
            knowledge_context=knowledge_context or "The knowledge base is empty.",
            available_tools=tool_descriptions
        )

    def _parse_response(self, text: str) -> list | None:
        """AIの応答テキストからJSONを抽出し、リストとして返す。"""
        try:
            # Handle potential markdown code blocks
            match = text.find('```json')
            if match != -1:
                start = match + 7
                end = text.rfind('```')
                json_text = text[start:end].strip()
            else:
                # Fallback for raw JSON
                start_bracket = text.find('[')
                end_bracket = text.rfind(']')
                if start_bracket != -1 and end_bracket != -1:
                    json_text = text[start_bracket:end_bracket+1]
                else:
                    logging.error("Could not find a JSON array in the planner's response.")
                    return None
            
            return json.loads(json_text)
        except json.JSONDecodeError as e:
            logging.error(f"Failed to parse JSON from planner: {e}\nResponse text: {text}")
            return None

    def _validate_output(self, output) -> bool:
        """プランナーの出力が正しいリスト形式で、必須キーを含んでいるか検証する。"""
        if not isinstance(output, list):
            logging.error(f"Planner output is not a list: {type(output)}")
            return False
        if not output:
            return True # Empty list is valid

        # Check the structure of the first task as a representative sample
        first_task = output[0]
        if not isinstance(first_task, dict):
            logging.error(f"Task in list is not a dictionary: {type(first_task)}")
            return False

        required_keys = [
            "task_id",
            "description",
            "dependencies",
            "status",
            "output_file",
            "tool_to_use",
            "tool_parameters"
        ]

        # Check if all required keys are present in the first task
        if not all(key in first_task for key in required_keys):
            missing_keys = [key for key in required_keys if key not in first_task]
            logging.error(f"Task dictionary is missing required keys: {missing_keys}")
            return False
            
        return True

# my_ai_agent/procedures/autonomous_procedure.py
import os
import json
import logging
import config
from .base_procedure import BaseProcedure
from agents.base_agent import BaseAgent

class AutonomousProcedure(BaseProcedure):
    """
    A concrete implementation of a procedure that autonomously plans, executes,
    and reflects on tasks to achieve a given goal.
    """
    def __init__(self, project_path, tool_registry, agents):
        super().__init__(project_path, tool_registry, agents)
        self._validate_agents()

    def _validate_agents(self):
        """Ensures that all necessary agents are present and correctly configured."""
        required_agents = ["planner", "executor", "reflector", "summariser"]
        for agent_name in required_agents:
            if agent_name not in self.agents:
                raise KeyError(f"Missing required agent in procedure: '{agent_name}'")
            if not isinstance(self.agents[agent_name], BaseAgent):
                raise TypeError(
                    f"Agent '{agent_name}' must be an instance of BaseAgent, "
                    f"but got {type(self.agents[agent_name]).__name__}"
                )
        logging.info("All agents successfully validated.")

    def run(self, goal: str):
        """
        Executes the autonomous loop of planning, executing, and reflecting.
        """
        logging.info(f"Starting autonomous procedure for goal: {goal}")

        # Initial Planning
        task_list = self._plan(goal)
        if not task_list:
            logging.critical("Initial planning failed. Aborting procedure.")
            return
        self._save_task_list(task_list)

        # Main Execution Loop
        loop_count = 0
        while loop_count < config.MAX_CONTROLLER_LOOPS:
            loop_count += 1

            task_list = self._load_task_list()
            current_task = self._find_next_task(task_list)

            if not current_task:
                logging.info("All tasks are completed. Procedure finished successfully.")
                break

            logging.info(f"--- Loop {loop_count}: Executing task {current_task['task_id']} ---")
            current_task["status"] = "in_progress"
            self._save_task_list(task_list)

            # Execute, Reflect, and Summarise
            result = self._execute(current_task, task_list)
            reflection = self._reflect_and_summarise(current_task, result)

            # Update task status based on reflection
            self._update_task_status(current_task['task_id'], reflection)

            # Re-plan if the task failed
            if reflection.get("status") == "FAIL":
                logging.warning(f"Task {current_task['task_id']} failed. Re-planning...")
                feedback = reflection.get("feedback_for_planner", "No specific feedback.")
                new_task_list = self._plan(goal, self._load_task_list(), feedback)
                if new_task_list:
                    self._save_task_list(new_task_list)
                else:
                    logging.error("Re-planning failed. Continuing with the current plan.")

        if loop_count >= config.MAX_CONTROLLER_LOOPS:
            logging.warning("Max controller loops reached. Procedure terminated.")

    def _plan(self, goal, task_list=None, feedback=""):
        """Invokes the planner agent to create or revise the task list."""
        knowledge_context = self._load_knowledge_base()
        task_list_json = json.dumps(task_list, indent=2, ensure_ascii=False) if task_list else "[]"
        
        new_plan = self.agents["planner"].run(
            goal=goal,
            knowledge_context=knowledge_context,
            task_list_json=task_list_json,
            feedback=feedback
        )
        return new_plan

    def _execute(self, task, task_list):
        """Executes a single task using either a tool or the executor agent."""
        context = self._gather_context_for_task(task, task_list)
        tool_to_use = task.get("tool_to_use")

        if tool_to_use:
            params = task.get("tool_parameters", {})
            result = self.tool_registry.call(tool_to_use, params)
        else:
            result = self.agents["executor"].run(task=task, context=context)

        # Save result to file
        output_filepath = os.path.join(self.project_path, task["output_file"])
        try:
            with open(output_filepath, "w", encoding="utf-8") as f:
                if isinstance(result, (dict, list)):
                    json.dump(result, f, indent=2, ensure_ascii=False)
                else:
                    f.write(str(result))
            logging.info(f"Saved task output to {output_filepath}")
        except Exception as e:
            logging.error(f"Error writing output file: {e}")
            return f"Error writing output file: {e}"
        return result

    def _reflect_and_summarise(self, task, result):
        """Reflects on the task result and updates the knowledge base."""
        reflection = self.agents["reflector"].run(task=task, result=str(result))
        if not reflection:
            reflection = {"status": "FAIL", "feedback_for_planner": "Reflector agent failed."}

        summary = self.agents["summariser"].run(task=task, result=str(result), reflection=reflection)
        if summary:
            self.tool_registry.call("update_knowledge", {"content_to_add": summary})
        
        return reflection

    def _update_task_status(self, task_id, reflection):
        """Updates the status of a task in the task list."""
        task_list = self._load_task_list()
        for task in task_list:
            if task["task_id"] == task_id:
                task["reflection"] = reflection
                status = reflection.get("status", "FAIL").upper()
                if status == "SUCCESS":
                    task["status"] = "completed"
                elif status == "REVISE":
                    task["status"] = "pending"
                else:
                    task["status"] = "failed"
                break
        self._save_task_list(task_list)

    def _gather_context_for_task(self, task, task_list):
        """Gathers the output from dependency tasks to form a context."""
        context = ""
        for dep_id in task.get("dependencies", []):
            dep_task = next((t for t in task_list if t["task_id"] == dep_id), None)
            if dep_task and dep_task.get("output_file"):
                try:
                    context += self.tool_registry.call("file_read", {"filepath": dep_task["output_file"]}) + "\n\n"
                except Exception as e:
                    context += f"Error reading dependency output for task {dep_id}: {e}\n\n"
        return context

    def _load_task_list(self):
        task_list_path = os.path.join(self.project_path, "task_list.json")
        if not os.path.exists(task_list_path):
            return []
        with open(task_list_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save_task_list(self, task_list):
        task_list_path = os.path.join(self.project_path, "task_list.json")
        with open(task_list_path, "w", encoding="utf-8") as f:
            json.dump(task_list, f, indent=2, ensure_ascii=False)

    def _find_next_task(self, task_list):
        for task in task_list:
            if task["status"] == "pending":
                if all(self._is_dependency_completed(dep_id, task_list) for dep_id in task.get("dependencies", [])):
                    return task
        return None

    def _is_dependency_completed(self, dep_id, task_list):
        dep_task = next((t for t in task_list if t["task_id"] == dep_id), None)
        return dep_task and dep_task["status"] == "completed"

    def _load_knowledge_base(self):
        try:
            return self.tool_registry.call("read_knowledge", {})
        except Exception as e:
            return f"Error loading knowledge base: {e}"

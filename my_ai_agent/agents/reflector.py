# agents/reflector.py

import os
import json
import logging
import tools.tool_registry as tool_registry
from .base_agent import BaseAgent

class ReflectorAgent(BaseAgent):
    """
    タスクの実行結果を評価し、フィードバックを生成するエージェント。
    """
    def __init__(self, llm, default_model_name: str, tool_registry: tool_registry.ToolRegistry):
        super().__init__(llm=llm, tool_registry=tool_registry, default_model_name=default_model_name)
        self.prompt_template = """
            # ROLE
            あなたは、タスクの実行結果を、その目的と照らし合わせて客観的に評価する、極めて厳格な品質保証アナリストです。

            # TASK UNDER REVIEW
            評価対象のタスク目標は以下の通りです。
            {{
            "task_id": "{task_id}",
            "description": "{task_description}"
            }}

            # EXECUTOR'S OUTPUT
            上記タスクに対する実行結果は以下の通りです。
            {executor_output}

            # CURRENT KNOWLEDGE BASE
            以下は、これまでのタスクで蓄積された知識の要約です。この情報を最優先のコンテキストとして利用し、過去の失敗を繰り返さず、既知の事実に基づいた計画を立ててください。
            {knowledge_context}

            # EVALUATION CRITERIA
            以下の基準で評価してください。
            - **目的達成度**: `description`で要求されたことが、`EXECUTOR'S OUTPUT`によって完全に満たされているか？
            - **品質**: 出力は論理的か？誤りや不足はないか？全体のゴールに貢献する品質か？
            - **次のアクション**: この結果をもってタスクを完了として良いか？やり直すべきか？それとも計画自体を見直すべきか？

            # INSTRUCTIONS
            評価結果を、以下のJSON形式で出力してください。**解説や前置きは一切不要です。**

            {{
            "evaluation": "（評価理由の簡潔な説明）",
            "score": （0.0から1.0の達成度スコア）,
            "status": "（SUCCESS | REVISE | FAIL）",
            "feedback_for_planner": "（FAILの場合、または計画修正が必要な場合の、プランナーへの具体的な指示）"
            }}

            # STATUS DEFINITIONS
            - **SUCCESS**: タスクは完全に達成された。次に進んで良い。
            - **REVISE**: 目的はほぼ達成したが、品質に問題あり。同じタスクを再度実行させるべき。（例：誤字が多い、情報が少し足りない）
            - **FAIL**: タスクの目的が達成できていない、またはアプローチが間違っている。計画の見直しが必要。

        """
 
    def _construct_prompt(self, task: dict, result: str, knowledge_context: str) -> str:
        """リフレクター用のプロンプトを構築する。"""
        # プロンプト内の波括弧をエスケープ
        prompt = self.prompt_template.format(
            task_id=task['task_id'],
            task_description=task['description'],
            executor_output=result,
            knowledge_context=knowledge_context,
        )
        # プレースホルダー内の波括弧を元に戻す
        prompt = prompt.replace(
            f"{{{{'task_id': '{task['task_id']}', 'description': '{task['description']}'}}}}",
            f"{{'task_id': '{task['task_id']}', 'description': '{task['description']}'}}"
        )
        return prompt

    def _parse_response(self, text: str) -> dict | None:
        """AIの応答テキストからJSONを抽出し、辞書として返す。"""
        try:
            start_bracket = text.find('{')
            end_bracket = text.rfind('}')
            if start_bracket != -1 and end_bracket != -1:
                json_text = text[start_bracket:end_bracket+1]
                return json.loads(json_text)
            return None
        except (json.JSONDecodeError, ValueError):
            return None

    def _validate_output(self, output) -> bool:
        """リフレクターの出力が正しい辞書形式で、必須キーを含んでいるか検証する。"""
        if not isinstance(output, dict):
            return False
        
        required_keys = ["evaluation", "score", "status"]
        return all(key in output for key in required_keys)
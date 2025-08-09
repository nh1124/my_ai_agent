# agents/base_agent.py
from abc import ABC, abstractmethod
from google.api_core import exceptions
import time
import logging
import config
from dotenv import load_dotenv
import os
from llm.base_llm import LLMWrapper
from tools.tool_registry import ToolRegistry

class BaseAgent(ABC):
    """
    全てのAIエージェントの基底となる抽象クラス。
    共通のAPI呼び出し、自己修正ループのロジックを持つ。
    """
    def __init__(self, llm: LLMWrapper, tool_registry: ToolRegistry, default_model_name: str):
        logging.info(f"Initializing {self.__class__.__name__} with default model: {default_model_name}")
        self.llm = llm # 👈 llmラッパーのインスタンスを保持
        self.tool_registry = tool_registry # 👈 ToolRegistryを保持
        self.default_model_name = default_model_name # デフォルトモデルとして保持

    @abstractmethod
    def _construct_prompt(self, *args, **kwargs) -> str:
        """プロンプトを構築する。継承先で必ず実装する。"""
        pass

    @abstractmethod
    def _validate_output(self, output) -> bool:
        """出力が期待するフォーマットか検証する。継承先で実装する。"""
        pass
    
    def _parse_response(self, text: str):
        """レスポンスを解釈する。基本的な実装。必要に応じて継承先でオーバーライドする。"""
        return text

    def run(self, *args, **kwargs):
        """自己修正ループを備えた、メインの実行メソッド。"""
        error_feedback = "" # エラーフィードバック用の変数

        for attempt in range(config.MAX_AGENT_RETRIES):   
            # ★★追加: 最初にナレッジベースを読む★★
            logging.info("🧠 現在のナレッジベースを読み込んでいます...")
            knowledge_context = self.tool_registry.call("read_knowledge", {})
            kwargs['knowledge_context'] = knowledge_context # 引数に知識を追加

            # プロンプトを構築（エラーフィードバックを含む）
            prompt = self._construct_prompt(*args, **kwargs) + error_feedback
            
            # ★★追加: プロンプトの内容をログに出力★★
            logging.info(f"📜 プロンプト内容:\n{prompt}")

            try:
                logging.info(f"🤖 {self.__class__.__name__} を呼び出しています... (試行 {attempt + 1}/{config.MAX_AGENT_RETRIES})")
                model_to_use = self.default_model_name
                response_text = self.llm.generate(prompt=prompt, model_name=model_to_use)
                parsed_output = self._parse_response(response_text)

                # 品質検定
                if self._validate_output(parsed_output):
                    logging.info(f"✅ {self.__class__.__name__} が有効な出力を生成しました。")
                    return parsed_output
                else:
                    error_feedback = "\n\n# PREVIOUS ATTEMPT FAILED\nYour last output was not in the correct format. Please review the instructions and format example, then try again."
                    logging.info(f"⚠️ {self.__class__.__name__} の出力が不正です。再生成を試みます。")

            except Exception as e:
                logging.info(f"❌ {self.__class__.__name__} の実行中にエラー: {e}")
                error_feedback = f"\n\n# PREVIOUS ATTEMPT FAILED\nAn error occurred: {e}. Please try to fix it."
        
        logging.info(f"🚨 {self.__class__.__name__} が{config.MAX_AGENT_RETRIES}回試行しましたが、有効な出力を得られませんでした。")
        return None # 失敗時はNoneを返す
# llm/base_llm.py
from abc import ABC, abstractmethod

class LLMWrapper(ABC):
    """全てのLLMラッパーの基底クラス。共通のインターフェースを定義する。"""

    @abstractmethod
    def generate(self, prompt: str, model_name: str) -> str:
        """
        指定されたプロンプトとモデル名で、LLMからの応答を生成する。
        """
        pass
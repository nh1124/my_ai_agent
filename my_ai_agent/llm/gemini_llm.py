# llm/gemini_llm.py
from google import genai
import os
import logging
import time
from google.api_core import exceptions
from .base_llm import LLMWrapper
from dotenv import load_dotenv
import config

class GeminiWrapper(LLMWrapper):
    def __init__(self):
        load_dotenv()
        gemini_api_key = os.getenv("GEMINI_API_KEY")
        if not gemini_api_key:
            raise ValueError("GEMINI_API_KEYが.envファイルに設定されていません。")
        
        # Configure the client with the API key
        self.client = genai.Client(api_key=gemini_api_key) 
        
    def generate(self, prompt: str, model_name: str) -> str:
        while True:
            try:
                response = self.client.models.generate_content(
                    model=model_name,
                    contents=prompt       
                )
                return response.text

            except exceptions.ResourceExhausted as e:
                wait_time = config.API_RETRY_WAIT_SECONDS
                logging.warning(f"🚨 APIレート制限に達しました (ResourceExhausted)。{wait_time}秒待機して再試行します...")
                time.sleep(wait_time)
                continue

            except Exception as e:
                # Catch-all for other exceptions, check if it's a 429 error
                if "429" in str(e):
                    wait_time = config.API_RETRY_WAIT_SECONDS
                    logging.warning(f"🚨 APIレート制限に達しました (429 in error string)。{wait_time}秒待機して再試行します...")
                    time.sleep(wait_time)
                    continue # Retry the loop
                else:
                    # For any other error, log it and raise it to the agent level
                    logging.error(f"❌ Gemini APIで予期せぬエラーが発生しました: {e}")
                    raise e

# tools/web_scraper.py
import requests
from bs4 import BeautifulSoup

DESCRIPTION = """
指定されたURLのウェブページの主要なテキストコンテンツを取得（スクレイピング）する。
Args: {"url": "スクレイピングしたいウェブページのURL。"}
"""

def run(url: str):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        # 不要なタグを除外
        for script in soup(["script", "style"]):
            script.decompose()
        text = soup.get_text(separator='\\n', strip=True)
        return f"URL '{url}' のスクレイピング結果:\n---\n{text}"
    except Exception as e:
        return f"エラー: URL '{url}' のスクレイピング中に問題が発生しました - {e}"
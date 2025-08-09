# tools/web_searcher.py
import os
import config
from googleapiclient.discovery import build

DESCRIPTION = f"""Performs a web search using the Google Custom Search API to find up-to-date information on a given query.
Args: {{"query": "The search query.", "num_results": "The number of results to return (optional, default is {config.WEB_SEARCH_NUM_RESULTS})."}}
"""

def run(query: str, num_results: int = config.WEB_SEARCH_NUM_RESULTS) -> str:
    """
    Google Custom Search APIを使用してWeb検索を実行し、結果を返す。

    Args:
        query (str): 検索クエリ。
        num_results (int): 取得する結果の数。

    Returns:
        str: 整形された検索結果、またはエラーメッセージ。
    """
    try:
        api_key = os.getenv("GOOGLE_API_KEY")
        cse_id = os.getenv("CSE_ID")
        
        if not api_key or not cse_id:
            return "エラー: GOOGLE_API_KEY または CSE_ID が.envファイルに設定されていません。"

        service = build("customsearch", "v1", developerKey=api_key)
        res = service.cse().list(q=query, cx=cse_id, num=num_results).execute()

        if 'items' not in res:
            return f"検索結果なし: クエリ '{query}'"

        formatted_results = f"Web検索結果: クエリ '{query}'\n---\n"
        for i, item in enumerate(res['items']):
            formatted_results += f"[{i+1}] {item['title']}\n"
            formatted_results += f"   URL: {item['link']}\n"
            formatted_results += f"   概要: {item.get('snippet', 'N/A')}\n\n"
        
        return formatted_results

    except Exception as e:
        return f"エラー: Web検索中に問題が発生しました - {e}"
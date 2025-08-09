# tools/knowledge_reader.py
import os

DESCRIPTION = """Reads the entire content of the central knowledge base file (`knowledge_base/summary.md`). Use this to get the cumulative understanding and context of the project before performing analysis or generation tasks.
Args: {}
"""

def run(project_path: str):
    """ナレッジベースのサマリーファイルを読み込む。"""
    filepath = os.path.join(project_path, "knowledge_base", "summary.md")
    try:
        if not os.path.exists(filepath):
            return "エラー: ナレッジベースファイル(summary.md)が見つかりません。"
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        return f"現在のナレッジベースの内容:\n---\n{content}\n---"
    except Exception as e:
        return f"エラー: ナレッジベースの読み込み中に問題が発生しました - {e}"
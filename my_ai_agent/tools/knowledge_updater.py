# tools/knowledge_updater.py
import os
from datetime import datetime

DESCRIPTION = """Appends new information to the central knowledge base file (`knowledge_base/summary.md`). Use this after a research or analysis task to record key findings and update the project's working memory.
Args: {"content_to_add": "The new information or summary to be added to the knowledge base."}
"""

def run(project_path: str, content_to_add: str):
    """ナレッジベースのサマリーファイルに情報を追記する。"""
    filepath = os.path.join(project_path, "knowledge_base", "summary.md")
    try:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        # 見出し付きで追記するフォーマット
        full_content = f"\n\n## Update at {timestamp}\n\n{content_to_add}\n"
        
        with open(filepath, 'a', encoding='utf-8') as f:
            f.write(full_content)
        return f"成功: ナレッジベースに新しい情報を追加しました。"
    except Exception as e:
        return f"エラー: ナレッジベースの更新中に問題が発生しました - {e}"
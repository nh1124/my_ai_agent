# tools/file_reader.py
import os

DESCRIPTION = """Reads the content of a single specified local file.
Args: {"filepath": "The path to the file, relative to the project root."}
"""

def run(project_path: str, filepath: str):
    """
    指定されたファイルを読み込み、その内容を返す。
    セキュリティのため、プロジェクトディレクトリ外のファイルへのアクセスはブロックする。

    Args:
        project_path (str): 現在のプロジェクトのルートパス。
        filepath (str): 読み込みたいファイルのパス（プロジェクトパスからの相対パス）。

    Returns:
        str: ファイルの内容、またはエラーメッセージ。
    """
    try:
        # セキュリティチェック: ファイルパスを正規化し、プロジェクトディレクトリ内にあることを確認
        base_path = os.path.abspath(project_path)
        target_path = os.path.abspath(os.path.join(base_path, filepath))

        if not target_path.startswith(base_path):
            return f"エラー: セキュリティ違反。プロジェクトディレクトリ外のファイル '{filepath}' にはアクセスできません。"

        if not os.path.exists(target_path):
            return f"エラー: ファイルが見つかりません: {filepath}"

        with open(target_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return f"ファイル '{filepath}' の内容:\n---\n{content}\n---"

    except Exception as e:
        return f"エラー: ファイル '{filepath}' の読み込み中に問題が発生しました - {e}"
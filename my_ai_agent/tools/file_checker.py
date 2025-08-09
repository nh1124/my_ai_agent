# tools/file_checker.py
import os

DESCRIPTION = """
指定されたファイルが 'materials' フォルダ内に存在するかどうかを確認する。
Args: {"filename": "確認したいファイル名（パスではなく、ファイル名のみ）"}
"""

def run(project_path: str, filename: str):
    """'materials' フォルダ内のファイルの存在を確認する。"""
    filepath = os.path.join(project_path, "materials", filename)
    if os.path.exists(filepath):
        return f"ファイル '{filename}' は 'materials' フォルダ内に存在します。"
    else:
        return f"ファイル '{filename}' は 'materials' フォルダ内に存在しません。"
# tools/document_converter.py
import pypandoc
import os

DESCRIPTION = """Converts a document from one format to another using Pandoc. Useful for creating final deliverables.
Args: {"source_file": "The path to the source file.", "output_format": "The desired output format (e.g., 'docx', 'pdf', 'html')."}
"""

def run(source_file: str, output_format: str = 'docx'):
    """
    指定されたファイルをPandocを使って別のフォーマットに変換する。

    Args:
        source_file (str): 変換元のファイルパス。
        output_format (str): 変換先のフォーマット ('docx', 'pdf', 'html'など)。

    Returns:
        str: 成功または失敗のメッセージ。
    """
    if not os.path.exists(source_file):
        return f"エラー: 変換元ファイルが見つかりません: {source_file}"

    # 出力ファイル名を自動生成 (例: report.md -> report.docx)
    output_file = os.path.splitext(source_file)[0] + '.' + output_format
    
    try:
        print(f"🔀 ファイル変換を実行中: {source_file} -> {output_file}")
        pypandoc.convert_file(
            source_file, 
            output_format, 
            outputfile=output_file, 
            extra_args=['--standalone']
        )
        return f"成功: '{os.path.basename(source_file)}' を '{os.path.basename(output_file)}' に変換しました。"
    except FileNotFoundError:
        return "エラー: Pandocがシステムにインストールされていないか、PATHが通っていません。"
    except Exception as e:
        return f"エラー: ファイル変換中に問題が発生しました - {e}"
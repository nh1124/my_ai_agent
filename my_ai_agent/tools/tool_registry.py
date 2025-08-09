# tools/tool_registry.py

from . import file_reader, web_searcher, document_converter, knowledge_reader, knowledge_updater, web_scraper, pdf_reader, human_interactor, file_checker
import logging

class ToolRegistry:
    def __init__(self, project_path: str):
        self.project_path = project_path
        # register tools with their descriptions
        self._tools = {
            "file_read": {"module": file_reader, "description": file_reader.DESCRIPTION},
            "web_search": {"module": web_searcher, "description": web_searcher.DESCRIPTION},
            "web_scraper": {"module": web_scraper, "description": web_scraper.DESCRIPTION},
            "convert_document": {"module": document_converter, "description": document_converter.DESCRIPTION},
            "read_knowledge": {"module": knowledge_reader, "description": knowledge_reader.DESCRIPTION},
            "update_knowledge": {"module": knowledge_updater, "description": knowledge_updater.DESCRIPTION},
            "pdf_reader": {"module": pdf_reader, "description": pdf_reader.DESCRIPTION},
            "human_interactor": {"module": human_interactor, "description": human_interactor.DESCRIPTION},
            "check_file_exists": {"module": file_checker, "description": file_checker.DESCRIPTION}
        }

    def get_tool_descriptions(self) -> str:
        """エージェントのプロンプトに埋め込むための、全ツールの説明文を生成する。"""
        descriptions = "利用可能なツールは以下の通りです:\n\n"
        for name, info in self._tools.items():
            descriptions += f"### ツール名: `{name}`\n"
            descriptions += f"説明:\n{info['description']}\n\n"
        return descriptions

    def call(self, tool_name: str, parameters: dict):
        """指定されたツールを呼び出す。"""
        if tool_name not in self._tools:
            return f"エラー: 不明なツール '{tool_name}'"

        tool_info = self._tools[tool_name]
        tool_module = tool_info["module"]
        
        # Add project_path to parameters for tools that need it
        if tool_name in ["file_read", "read_knowledge", "update_knowledge", "check_file_exists"]:
             parameters['project_path'] = self.project_path

        try:
            logging.info(f"Calling tool '{tool_name}' with parameters: {parameters}")
            return tool_module.run(**parameters)
        except Exception as e:
            logging.error(f"Error while calling tool '{tool_name}': {e}")
            return f"エラー: ツール '{tool_name}' の実行中に問題が発生しました - {e}"

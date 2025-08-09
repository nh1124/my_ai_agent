# tools/human_interactor.py

DESCRIPTION = """
AI自身では解決できない矛盾や、判断に必要な情報が不足している場合に、人間のユーザーに質問して指示を仰ぐための最終手段。
Args: {"question": "ユーザーに問いかける、明確で具体的な質問文。"}
"""

def run(question: str) -> str:
    """
    ユーザーに質問を提示し、その回答を待つ。
    """
    print("\\n" + "="*50)
    print("🤖 AIエージェントからの質問です:")
    print(f"   {question}")
    print("="*50)
    
    answer = input("あなたの回答を入力してください > ")
    
    return f"人間のユーザーからの回答: '{answer}'"
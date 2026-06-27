# -*- coding: utf-8 -*-
"""
答案输入工具 - 与 zhidao_master.py 配合使用

使用方法:
1. 播放器遇到新题时会在终端显示题目和选项
2. 同时将题目保存到 current_quiz.json
3. 在本工具中输入正确答案（选项文本），按回车
4. 程序会自动匹配并记录到题库

快捷命令:
  - 直接输入选项文本（完整或部分）
  - 输入 Q 退出
"""
import sys
import os
import json
from pathlib import Path

# 共享数据目录（与 zhidao_master.py 共用）
DATA_DIR = Path.home() / "zhidao-data"
DATA_DIR.mkdir(exist_ok=True)
ANSWER_FILE = DATA_DIR / "answer_input.txt"
QUIZ_FILE = DATA_DIR / "current_quiz.json"


def load_current_quiz():
    try:
        with open(QUIZ_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return None


def save_answer(text):
    with open(ANSWER_FILE, 'w', encoding='utf-8') as f:
        f.write(text.strip())


def main():
    print("=" * 50)
    print("  答案输入工具")
    print("=" * 50)

    quiz = load_current_quiz()
    if quiz:
        print(f"\n当前题目: {quiz.get('question', '')[:60]}")
        print(f"\n选项:")
        for i, opt in enumerate(quiz.get('options', [])):
            print(f"  {i+1}. {opt[:50]}")
    else:
        print("\n当前无待答题目（播放器尚未遇到新题）")

    print("\n" + "-" * 50)
    print("输入正确答案（输入选项文本或序号），按回车确认")
    print("输入 Q 退出")
    print("-" * 50)

    while True:
        try:
            user_input = input("\n答案: ").strip()
            if not user_input:
                continue
            if user_input.upper() == 'Q':
                print("退出")
                break

            save_answer(user_input)
            print(f"[已提交] 答案: {user_input}")
            print("→ 播放器将在下一轮检测时自动记录并应用此答案")

            # 检查下一个题目
            quiz = load_current_quiz()
            if quiz:
                print(f"\n当前题目: {quiz.get('question', '')[:60]}")
                print(f"选项: {' / '.join(o[:25] for o in quiz.get('options', [])[:4])}")
        except (EOFError, KeyboardInterrupt):
            print("\n退出")
            break


if __name__ == "__main__":
    main()

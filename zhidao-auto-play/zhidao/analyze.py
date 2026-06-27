"""
分析知到页面结构
"""

# 读取HTML
with open('D:/zhidao-auto-play/zhidao/page.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 搜索关键词
keywords = ['answer', 'question', 'quiz', '答题', '选项', '单选', '多选', 'video', 'chapter', 'lesson', 'dialog', 'el-dialog']

for kw in keywords:
    count = html.lower().count(kw.lower())
    if count > 0:
        print(f"{kw}: {count} 次")

# 搜索特定的元素
print("\n=== 搜索特定选择器 ===")

import re

# 查找video标签
videos = re.findall(r'<video[^>]*>', html, re.I)
print(f"video标签: {len(videos)} 个")

# 查找dialog相关内容
dialogs = re.findall(r'class="[^"]*dialog[^"]*"', html, re.I)
print(f"dialog类: {len(dialogs)} 个")
for d in dialogs[:10]:
    print(f"  {d[:80]}")

# 查找选项相关
options = re.findall(r'<span[^>]*class="[^"]*option[^"]*"[^>]*>', html, re.I)
print(f"\n选项元素: {len(options)} 个")

# 查找确定/提交按钮
buttons = re.findall(r'<span[^>]*class="[^"]*btn[^"]*"[^>]*>', html, re.I)
print(f"\n按钮元素: {len(buttons)} 个")
for b in buttons[:10]:
    print(f"  {b[:80]}")

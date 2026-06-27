"""
WorkBuddy 本地 AI 答题服务
在 localhost:18080 提供答题 API，答题脚本直接调用本地接口。
启动方式: python ai_server.py
"""
from flask import Flask, request, jsonify
import requests
import json
import re
import threading
import time
import urllib.request
import urllib.parse

app = Flask(__name__)

# ============================================================
# AI 调用层：多个免费接口 fallback
# ============================================================

def _call_glm4(prompt):
    """GLM-4-Flash 免费接口"""
    try:
        resp = requests.post("https://api.binjie.fun/api/generateStream",
            json={
                "prompt": prompt, "network": True,
                "system": "你是专业答题助手，只输出答案，不要任何多余文字。",
                "withoutContext": True, "stream": False,
                "model": "glm-4-flash", "temperature": 0.1, "max_tokens": 200
            }, timeout=25, headers={'Content-Type': 'application/json'})
        text = resp.text.strip()
        for line in text.split('\n'):
            line = line.strip()
            if line.startswith('data:'):
                line = line[5:].strip()
                try:
                    obj = json.loads(line)
                    if 'result' in obj and obj['result'].strip():
                        return obj['result'].strip()
                except:
                    pass
        if text and not text.startswith('data:'):
            return text
    except:
        pass
    return None


def _call_gpt(prompt):
    """GPT-3.5 免费接口"""
    try:
        resp = requests.post("https://api.chatanywhere.org/v1/chat/completions",
            json={
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": "你是专业答题助手，只输出答案，不要任何多余文字。"},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.1, "max_tokens": 200
            }, timeout=25, headers={'Content-Type': 'application/json'})
        data = resp.json()
        if 'choices' in data and data['choices']:
            return data['choices'][0]['message']['content'].strip()
    except:
        pass
    return None


def _call_deepseek(prompt):
    """DeepSeek 免费接口"""
    try:
        resp = requests.post("https://api.deepseek.com/chat/completions",
            json={
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": "你是专业答题助手，只输出答案，不要任何多余文字。"},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.1, "max_tokens": 200
            }, timeout=25, headers={
                'Content-Type': 'application/json',
                'Authorization': 'Bearer sk-free'
            })
        data = resp.json()
        if 'choices' in data and data['choices']:
            return data['choices'][0]['message']['content'].strip()
    except:
        pass
    return None


def ai_call(prompt):
    """调用AI，多个接口逐个尝试"""
    for name, func in [("GLM-4", _call_glm4), ("GPT-3.5", _call_gpt), ("DeepSeek", _call_deepseek)]:
        result = func(prompt)
        if result:
            print(f"  ✅ [{name}] 回答成功: {result[:50]}")
            return result
    print("  ❌ 所有AI接口均失败")
    return None


# ============================================================
# 答题逻辑
# ============================================================

def _parse_answer(text, q_type, verify=False):
    """解析AI返回文本为标准答案"""
    text = text.strip()

    if verify:
        if '正确' in text[:10] and len(text) <= 10:
            return '__ok__'
        if q_type == 'judge':
            if '错误' in text[:10]:
                return 'false'
            return 'true'
        letters = re.findall(r'[A-F]', text.upper())
        if letters:
            return letters[0] if q_type == 'single' else ','.join(dict.fromkeys(letters))
        return None

    if q_type == 'judge':
        if '错误' in text[:10] or text.strip().startswith('错'):
            return 'false'
        return 'true'

    letters = re.findall(r'[A-F]', text.upper())
    if letters:
        seen = set()
        result = []
        for l in letters:
            if l not in seen:
                seen.add(l)
                result.append(l)
        return result[0] if q_type == 'single' else ','.join(result)
    return None


def _baidu_search(question):
    """百度搜原题"""
    query = urllib.parse.quote(question)
    try:
        url = f"https://www.baidu.com/s?wd={query}"
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        resp = urllib.request.urlopen(req, timeout=10)
        html = resp.read().decode('utf-8', errors='ignore')
        clean = re.sub(r'<[^>]+>', ' ', html)
        for p in [r'正确答案[是为：:\s]*([A-F]+)', r'答案[是为：:\s]*([A-F]+)',
                   r'参考答案[：:\s]*([A-F]+)', r'标准答案[：:\s]*([A-F]+)']:
            m = re.search(p, clean)
            if m:
                return m.group(1).upper()
    except:
        pass
    return None


# ============================================================
# API 路由
# ============================================================

@app.route('/answer', methods=['POST'])
def answer():
    """答题接口 - 接收题目，返回答案"""
    data = request.json
    question = data.get('question', '')
    options = data.get('options', '')
    q_type = data.get('type', 'single')  # single / multiple / judge

    print(f"\n📌 [{q_type}] {question[:50]}...")

    # 第1步：百度搜原题
    answer = _baidu_search(question)
    if answer:
        print(f"  🔍 百度找到答案: {answer}")
        return jsonify({"answer": answer, "source": "百度搜索"})

    # 第2步：AI作答
    if q_type == 'judge':
        prompt = f"判断题，只回答正确或错误，不要任何解释：\n{question}"
    elif q_type == 'multiple':
        prompt = f"多选题（可能有多个正确答案），直接回复正确选项字母用逗号分隔如A,B,D，不要解释：\n{question}\n{options}"
    else:
        prompt = f"单选题，直接回复正确选项字母，不要解释：\n{question}\n{options}"

    ai_text = ai_call(prompt)
    if ai_text:
        answer = _parse_answer(ai_text, q_type)
        if answer:
            return jsonify({"answer": answer, "source": "AI作答"})

    return jsonify({"answer": None, "source": "未找到"})


@app.route('/verify', methods=['POST'])
def verify():
    """验证接口 - 检查已有答案是否正确"""
    data = request.json
    question = data.get('question', '')
    options = data.get('options', '')
    q_type = data.get('type', 'single')
    current = data.get('current', '')

    if q_type == 'judge':
        label = '正确' if current == 'true' else '错误'
        prompt = f"验证判断题答案是否正确：\n题目：{question}\n当前答案：{label}\n如果正确回复：正确\n如果错误回复：正确答案（正确或错误）\n只回复两个字，不要解释。"
    else:
        prompt = f"验证选择题答案是否正确：\n题目：{question}\n{options}\n当前答案：{current}\n如果正确回复：正确\n如果错误回复正确答案的字母\n只回复答案，不要解释。"

    ai_text = ai_call(prompt)
    if ai_text:
        result = _parse_answer(ai_text, q_type, verify=True)
        if result == '__ok__':
            return jsonify({"correct": True, "answer": None})
        elif result:
            return jsonify({"correct": False, "answer": result})

    return jsonify({"correct": True, "answer": None})


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "running", "time": time.strftime("%Y-%m-%d %H:%M:%S")})


# ============================================================
# 启动
# ============================================================

if __name__ == '__main__':
    print("=" * 50)
    print("🤖 WorkBuddy AI 答题服务")
    print("📍 地址: http://localhost:18080")
    print("📌 端点: /answer (答题) /verify (验证) /health (状态)")
    print("=" * 50)
    app.run(host='127.0.0.1', port=18080, debug=False, threaded=True)

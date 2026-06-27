import warnings; warnings.filterwarnings('ignore')
import sys, io, time, re, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from selenium import webdriver

# 连接用户的Edge浏览器
options = webdriver.EdgeOptions()
options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
driver = webdriver.Edge(options=options)

print(f"当前URL: {driver.current_url}")

# 在当前页面JS中发fetch请求搜索（绕过反爬）
result = driver.execute_async_script('''
    var callback = arguments[arguments.length - 1];
    var query = '中美两国元首在韩国釜山会晤 这次会晤发生在什么时候 答案';
    fetch('https://cn.bing.com/search?q=' + encodeURIComponent(query) + '&setlang=zh-CN')
        .then(function(r) { return r.text(); })
        .then(function(html) {
            // 提取搜索结果
            var clean = html.replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ');
            // 找答案
            var matches = clean.match(/答案[^。]{0,50}/g);
            callback({
                matches: matches ? matches.slice(0, 5) : [],
                snippet: clean.substring(0, 500)
            });
        })
        .catch(function(e) {
            callback({error: e.message});
        });
''')

print(json.dumps(result, ensure_ascii=False, indent=2))
driver.quit()

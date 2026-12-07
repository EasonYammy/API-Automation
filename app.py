from flask import Flask, render_template_string, request, jsonify, send_from_directory
import subprocess
import os
import threading
import sqlite3
from datetime import datetime

app = Flask(__name__)

# ==========================================
# 数据库初始化（如果表不存在则创建）
# ==========================================
def init_db():
    conn = sqlite3.connect('test_records.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exec_time TEXT,
            module TEXT,
            status TEXT
        )
    ''')
    conn.commit()
    conn.close()

# 启动时先初始化数据库
init_db()

# 前端 HTML（增加了历史记录表格）
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>自动化测试平台</title>
    <style>
        body { font-family: Arial; text-align: center; margin-top: 50px; background-color: #f4f4f9; }
        h1 { color: #333; }
        select { padding: 10px; font-size: 16px; border-radius: 5px; border: 1px solid #ccc; }
        button {
            padding: 12px 25px; font-size: 16px; background-color: #007bff;
            color: white; border: none; border-radius: 5px; cursor: pointer;
            margin-top: 20px; display: block; margin-left: auto; margin-right: auto;
        }
        button:hover { background-color: #0056b3; }
        button:disabled { background-color: #ccc; cursor: not-allowed; }
        #status { margin-top: 20px; font-size: 16px; color: #555; }
        #report-link { display: none; margin-top: 20px; font-size: 18px; font-weight: bold; }
        
        /* 表格样式 */
        table { margin: 30px auto; border-collapse: collapse; width: 60%; background: white; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
        th, td { border: 1px solid #ddd; padding: 12px; text-align: center; }
        th { background-color: #007bff; color: white; }
        tr:nth-child(even) { background-color: #f2f2f2; }
    </style>
</head>
<body>
    <h1>🚀 接口自动化测试平台</h1>
    
    <div style="margin-bottom: 20px;">
        <label>测试模块：</label>
        <select id="module-select">
            <option value="ALL">全量测试</option>
            <option value="CATEGORY">只测分类模块</option>
            <option value="WHITELIST">只测白名单模块</option>
        </select>
    </div>

    <button id="run-btn" onclick="runTest()">开始测试</button>
    
    <div id="status"></div>
    <a id="report-link" href="#" target="_blank">👉 点击查看最新测试报告</a>

    <hr style="width: 60%; margin-top: 40px;">
    
    <h2>📊 历史执行记录</h2>
    <table id="history-table">
        <thead>
            <tr>
                <th>执行时间</th>
                <th>测试模块</th>
                <th>执行状态</th>
            </tr>
        </thead>
        <tbody>
            <!-- 数据由 JS 动态填充 -->
        </tbody>
    </table>

    <script>
        // 页面加载时，自动拉取历史记录
        window.onload = function() {
            loadHistory();
        };

        function loadHistory() {
            fetch('/api/history')
            .then(response => response.json())
            .then(data => {
                const tbody = document.querySelector('#history-table tbody');
                tbody.innerHTML = ""; 
                data.forEach(row => {
                    const tr = document.createElement('tr');
                    // 如果是 SUCCESS 显示绿色，FAILED 显示红色
                    const color = row.status === '成功' ? 'green' : 'red';
                    tr.innerHTML = `
                        <td>${row.exec_time}</td>
                        <td>${row.module}</td>
                        <td style="color:${color}; font-weight:bold;">${row.status}</td>
                    `;
                    tbody.appendChild(tr);
                });
            });
        }

        function runTest() {
            const btn = document.getElementById('run-btn');
            const status = document.getElementById('status');
            const link = document.getElementById('report-link');
            
            const module = document.getElementById('module-select').value;

            btn.disabled = true;
            btn.innerText = "任务下发中...";
            status.innerText = `正在后台执行 [${module}] 测试...`;
            link.style.display = "none";

            fetch('/api/run', { 
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ module: module })
            })
            .then(response => response.json())
            .then(data => {
                btn.disabled = false;
                btn.innerText = "重新测试";
                if (data.status === 'success') {
                    status.innerText = "✅ 任务执行完成！";
                    link.href = "/report/?t=" + new Date().getTime();
                    link.style.display = "block";
                    // 执行完后，刷新历史记录表格
                    loadHistory();
                } else {
                    status.innerText = "❌ 执行失败：" + data.message;
                }
            })
            .catch(error => {
                btn.disabled = false;
                btn.innerText = "重新测试";
                status.innerText = "❌ 请求失败，请查看控制台。";
            });
        }
    </script>
</body>
</html>
"""

def run_pytest_in_background(module):
    print(f"\n>> 后台线程开始执行自动化测试 | 模块: {module}")
    cmd = "pytest"
    if module == 'CATEGORY':
        cmd += " test_iot_category.py"
    elif module == 'WHITELIST':
        cmd += " test_iot_whitelist.py"
    cmd += " --alluredir=./allure-results --clean-alluredir"
    
    # 执行 pytest 并捕获返回状态码 (0成功，1失败)
    result = subprocess.run(cmd, shell=True)
    status_text = "成功" if result.returncode == 0 else "失败"
    
    # 保存到数据库
    conn = sqlite3.connect('test_records.db')
    cursor = conn.cursor()
    exec_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('INSERT INTO history (exec_time, module, status) VALUES (?, ?, ?)', (exec_time, module, status_text))
    conn.commit()
    conn.close()
    
    print(f">> 后台线程测试执行结束！状态: {status_text}\n")

@app.route('/')
def index():
    response = app.make_response(render_template_string(HTML_TEMPLATE))
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response

@app.route('/api/run', methods=['POST'])
def run_test():
    try:
        data = request.json
        module = data.get('module', 'ALL')

        t = threading.Thread(target=run_pytest_in_background, args=(module,))
        t.start()
        
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

@app.route('/api/history', methods=['GET'])
def get_history():
    """读取数据库中的历史记录，倒序返回"""
    conn = sqlite3.connect('test_records.db')
    cursor = conn.cursor()
    cursor.execute('SELECT exec_time, module, status FROM history ORDER BY id DESC LIMIT 10')
    rows = cursor.fetchall()
    conn.close()
    
    # 转成字典列表返回给前端
    history_list = [{"exec_time": r[0], "module": r[1], "status": r[2]} for r in rows]
    return jsonify(history_list)

@app.route('/report/')
def view_report():
    report_dir = os.path.abspath("./allure-report")
    if os.path.exists(os.path.join(report_dir, "index.html")):
        return send_from_directory(report_dir, "index.html")
    else:
        return "❌ 报告不存在，请先运行测试！"

@app.route('/report/<path:filename>')
def report_files(filename):
    report_dir = os.path.abspath("./allure-report")
    return send_from_directory(report_dir, filename)

# if __name__ == '__main__':
#     app.run(host='0.0.0.0', port=5000, debug=True)
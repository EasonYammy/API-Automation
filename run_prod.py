from waitress import serve
from app import app

# 启动生产级服务器，监听所有网卡的 5000 端口
print("🚀 生产级测试平台正在启动，请在局域网访问 http://你的IP:5000")
serve(app, host='0.0.0.0', port=5000)
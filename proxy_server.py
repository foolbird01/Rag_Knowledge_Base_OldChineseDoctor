"""
简单的 HTTP 代理服务器，将请求转发到 Streamlit
"""
from http.server import HTTPServer, SimpleHTTPRequestHandler
# Python 标准库，用来搭建 HTTP 服务器
# HTTPServer → HTTP 服务器
# SimpleHTTPRequestHandler → 简单的请求处理器

import urllib.request
# 用来发送 HTTP 请求（转发给 Streamlit 后端）

import threading
import socket

BACKEND = "http://localhost:8501"
# Streamlit 默认运行在 8501 端口


class ProxyHandler(SimpleHTTPRequestHandler):
    """代理请求处理器"""

    def do_GET(self):
        """处理 GET 请求"""
        self.proxy_request()
        # 所有 GET 请求都转发给后端

    def do_POST(self):
        """处理 POST 请求"""
        self.proxy_request()
        # 所有 POST 请求也转发

    def proxy_request(self):
        """转发请求的核心逻辑"""

        # ---- 第1步：构建目标 URL ----
        url = BACKEND + self.path
        # self.path 是请求路径，比如 "/api/data"
        # 拼成完整的后端 URL：http://localhost:8501/api/data

        # ---- 第2步：获取请求体（如果是 POST） ----
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length) if content_length > 0 else None
        # self.rfile 是请求的输入流
        # 读取 content_length 长度的字节

        # ---- 第3步：转发请求 ----
        try:
            req = urllib.request.Request(url, data=body, method=self.command)
            # 创建一个新的请求对象，目标地址是后端

            for header, value in self.headers.items():
                if header.lower() not in ('host', 'connection'):
                    req.add_header(header, value)
            # 复制原始请求的头部（排除 host 和 connection，这两个要重新设置）

            req.add_header('X-Forwarded-For', self.client_address[0])
            # X-Forwarded-For 告诉后端：原始请求来自哪个 IP

            with urllib.request.urlopen(req, timeout=30) as response:
                # 发送请求，等待响应，超时 30 秒

                response_body = response.read()
                response_headers = dict(response.headers)

                self.send_response(response.status)
                # 发送响应状态码（如 200、404 等）

                for header, value in response_headers.items():
                    if header.lower() not in ('transfer-encoding', 'connection'):
                        self.send_header(header, value)
                self.end_headers()
                # 复制后端的响应头部

                self.wfile.write(response_body)
                # 把后端的响应体发给客户端

        except Exception as e:
            self.send_error(502, f"代理错误: {str(e)}")
            # 502 = Bad Gateway，代理服务器转发失败

    def log_message(self, format, *args):
        """减少日志输出（覆盖默认的日志方法，让它什么都不打印）"""
        pass


def get_free_port():
    """获取一个空闲端口"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        # 绑定到端口 0 = 让操作系统自动分配一个空闲端口
        return s.getsockname()[1]
        # 返回分配到的端口号


def run_proxy():
    """启动代理服务器"""
    port = get_free_port()
    server = HTTPServer(('0.0.0.0', port), ProxyHandler)
    # '0.0.0.0' 监听所有网卡的请求（局域网可访问）
    print(f"[INFO] 代理服务器启动在端口 {port}")
    print(f"[INFO] 转发到 {BACKEND}")
    server.serve_forever()
    # serve_forever() 一直运行，等待请求


if __name__ == '__main__':
    run_proxy()
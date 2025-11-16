#!/usr/bin/env python3
"""
知识图谱可视化与问答系统 - 后端服务
提供简单的HTTP服务器和问答API
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import re
from datetime import datetime
import os

class KnowledgeGraphHandler(SimpleHTTPRequestHandler):
    """自定义HTTP请求处理器"""
    
    def __init__(self, *args, **kwargs):
        # 设置当前目录为服务根目录
        super().__init__(*args, directory=os.getcwd(), **kwargs)
    
    def do_GET(self):
        """处理GET请求"""
        # 处理根路径重定向到111.html
        if self.path == '/':
            self.path = '/111.html'
        
        # 处理问答API请求
        if self.path == '/api/qa':
            self.handle_qa_request()
        else:
            # 默认文件服务
            super().do_GET()
    
    def do_POST(self):
        """处理POST请求"""
        if self.path == '/api/qa':
            # 处理问答API请求
            self.handle_qa_request()
        else:
            self.send_error(404, "File not found")
    
    def handle_qa_request(self):
        """处理问答请求"""
        # 获取请求数据
        if self.headers.get('Content-Length'):
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                question = data.get('question', '')
            except:
                question = ''
        else:
            question = ''
        
        # 生成回答
        answer = self.generate_answer(question)
        
        # 返回响应
        response = {
            'question': question,
            'answer': answer,
            'timestamp': datetime.now().isoformat()
        }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
    
    def generate_answer(self, question):
        """根据问题生成回答"""
        question_lower = question.lower()
        
        # 图数据库相关问题
        if re.search(r'图|数据库|节点|关系|可视化', question_lower):
            return "左侧展示的是知识图谱的可视化，使用Cytoscape.js实现。它展示了人工智能相关技术的关系网络。您可以使用上方的按钮切换不同的布局方式。"
        
        # 图表相关问题
        elif re.search(r'图表|数据|统计|分析|柱状图|折线图|饼图', question_lower):
            return "右侧展示了AI技术领域的分析图表，使用ECharts实现。包括热度分析、发展趋势和领域分布。您可以使用上方的按钮切换不同的图表类型。"
        
        # 技术相关问题
        elif re.search(r'人工智能|AI|机器学习|深度学习|自然语言处理|计算机视觉', question_lower):
            return "这是一个展示AI技术知识图谱的系统。左侧显示技术之间的关系，右侧展示相关数据分析。您可以询问具体的技术细节或系统功能。"
        
        # 系统功能问题
        elif re.search(r'帮助|功能|怎么用|如何使用', question_lower):
            return "本系统包含三个主要功能：1) 左侧知识图谱可视化 2) 右侧数据分析图表 3) 右下角智能问答。您可以尝试问我具体问题，或直接操作界面上的控件。"
        
        # 问候语
        elif re.search(r'你好|您好|hello|hi', question_lower):
            return "您好！我是您的智能问答助手。我可以帮助您分析图数据库和图表数据。请问有什么可以帮您的？"
        
        # 默认回答
        else:
            return "我理解您的问题了。这个系统集成了知识图谱可视化、数据分析和智能问答功能。如果您有具体问题，可以更详细地描述吗？"

def run_server(port=8000):
    """运行HTTP服务器"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, KnowledgeGraphHandler)
    print(f"服务器启动在 http://localhost:{port}")
    print("请打开浏览器访问 http://localhost:8000/111.html")
    print("按 Ctrl+C 停止服务器")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n服务器已停止")

if __name__ == '__main__':
    run_server()
# app.py
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import pyodbc
import requests
import json
from datetime import datetime
from dify_service import DifyService
from database import execute_query, save_query_history, get_query_history
from config import Config

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # 用于会话管理

# 基础路由
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/query', methods=['POST'])
def handle_query():
    # 获取用户输入
    user_input = request.form.get('query')
    
    if not user_input:
        return jsonify({'error': '请输入查询内容'})
    
    # 调用 Dify 服务
    dify_service = DifyService()
    dify_response = dify_service.send_query(user_input)
    
    if not dify_response:
        return jsonify({'error': 'Dify 服务调用失败，请检查API配置'})
    
    # 解析 Dify 返回的 SQL
    sql_query = dify_service.parse_sql_response(dify_response)
    
    if not sql_query:
        # 尝试从其他可能的字段获取SQL
        if 'metadata' in dify_response and 'sql_query' in dify_response['metadata']:
            sql_query = dify_response['metadata']['sql_query']
        else:
            return jsonify({
                'error': '无法从 Dify 响应中解析出 SQL 查询',
                'dify_response': dify_response  # 返回原始响应用于调试
            })
    
    # 执行数据库查询
    results = execute_query(sql_query)
    
    if results is None:
        return jsonify({'error': '数据库查询执行失败，请检查SQL语法或数据库连接'})
    
    # 保存查询历史
    query_id = save_query_history(user_input, sql_query, results)
    
    # 存储到session以便后续查看
    if 'recent_queries' not in session:
        session['recent_queries'] = []
    
    session['recent_queries'].append({
        'id': query_id,
        'input': user_input,
        'sql': sql_query,
        'timestamp': datetime.now().isoformat()
    })
    session.modified = True
    
    return jsonify({
        'success': True,
        'query': sql_query,
        'results': results,
        'query_id': query_id,
        'result_count': len(results)
    })

@app.route('/history')
def show_history():
    # 从数据库获取查询历史
    history = get_query_history(limit=20)
    return render_template('history.html', history=history)

@app.route('/query/<int:query_id>')
def show_query_detail(query_id):
    # 获取特定查询的详细信息
    query_detail = get_query_detail(query_id)
    if not query_detail:
        return "查询记录不存在", 404
    
    # 尝试解析存储的JSON结果
    try:
        results = json.loads(query_detail['result_data']) if query_detail['result_data'] else []
    except:
        results = []
    
    return render_template('query_detail.html', 
                         query_detail=query_detail, 
                         results=results)

# API端点：获取查询结果（用于AJAX）
@app.route('/api/query/<int:query_id>')
def api_query_detail(query_id):
    query_detail = get_query_detail(query_id)
    if not query_detail:
        return jsonify({'error': '查询记录不存在'}), 404
    
    try:
        results = json.loads(query_detail['result_data']) if query_detail['result_data'] else []
    except:
        results = []
    
    return jsonify({
        'success': True,
        'query_detail': query_detail,
        'results': results
    })

# 错误处理
@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', error_message="页面未找到"), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('error.html', error_message="服务器内部错误"), 500

if __name__ == '__main__':
    app.run(debug=True)
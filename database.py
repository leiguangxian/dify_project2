# database.py
import pyodbc
import json
from datetime import datetime
from config import CONNECTION_STRING

def get_db_connection():
    try:
        conn = pyodbc.connect(CONNECTION_STRING)
        return conn
    except Exception as e:
        print(f"数据库连接错误: {str(e)}")
        return None

def execute_query(query, params=None):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # 获取列名
            columns = [column[0] for column in cursor.description]
            
            # 获取数据
            results = []
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))
            
            cursor.close()
            conn.close()
            return results
        except Exception as e:
            print(f"查询执行错误: {str(e)}")
            return None
    return None

def save_query_history(user_input, sql_query, results):
    """保存查询历史到数据库"""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            
            # 将结果转换为JSON字符串存储
            result_json = json.dumps(results, ensure_ascii=False, default=str) if results else None
            
            # 插入历史记录
            cursor.execute("""
                INSERT INTO query_history (user_input, generated_sql, result_data, result_count, created_at)
                OUTPUT INSERTED.id
                VALUES (?, ?, ?, ?, ?)
            """, user_input, sql_query, result_json, len(results), datetime.now())
            
            # 获取插入的ID
            query_id = cursor.fetchval()
            
            conn.commit()
            cursor.close()
            conn.close()
            
            return query_id
        except Exception as e:
            print(f"保存查询历史错误: {str(e)}")
            # 如果表不存在，创建表
            if "Invalid object name 'query_history'" in str(e):
                create_history_table()
                return save_query_history(user_input, sql_query, results)  # 重试
            return None
    return None

def get_query_history(limit=20):
    """获取查询历史记录"""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT TOP (?) id, user_input, generated_sql, result_count, created_at
                FROM query_history 
                ORDER BY created_at DESC
            """, limit)
            
            history = []
            for row in cursor.fetchall():
                history.append({
                    'id': row[0],
                    'user_input': row[1],
                    'generated_sql': row[2],
                    'result_count': row[3],
                    'created_at': row[4]
                })
            
            cursor.close()
            conn.close()
            return history
        except Exception as e:
            print(f"获取查询历史错误: {str(e)}")
            # 如果表不存在，创建表
            if "Invalid object name 'query_history'" in str(e):
                create_history_table()
                return []  # 返回空列表
            return []
    return []

def get_query_detail(query_id):
    """获取特定查询的详细信息"""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, user_input, generated_sql, result_data, result_count, created_at
                FROM query_history 
                WHERE id = ?
            """, query_id)
            
            row = cursor.fetchone()
            if row:
                query_detail = {
                    'id': row[0],
                    'user_input': row[1],
                    'generated_sql': row[2],
                    'result_data': row[3],
                    'result_count': row[4],
                    'created_at': row[5]
                }
                
                cursor.close()
                conn.close()
                return query_detail
            
            cursor.close()
            conn.close()
            return None
        except Exception as e:
            print(f"获取查询详情错误: {str(e)}")
            return None
    return None

def create_history_table():
    """创建查询历史表"""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE query_history (
                    id INT IDENTITY(1,1) PRIMARY KEY,
                    user_input TEXT NOT NULL,
                    generated_sql TEXT NOT NULL,
                    result_data TEXT,
                    result_count INT,
                    created_at DATETIME DEFAULT GETDATE()
                )
            """)
            conn.commit()
            cursor.close()
            conn.close()
            print("查询历史表创建成功")
        except Exception as e:
            print(f"创建查询历史表错误: {str(e)}")
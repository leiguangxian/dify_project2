# dify_service.py
import requests
import json
import re
from config import Config

class DifyService:
    def __init__(self):
        self.api_key = Config.DIFY_API_KEY
        self.app_id = Config.DIFY_APP_ID
        self.base_url = Config.DIFY_BASE_URL
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
    
    def send_query(self, user_input):
        """发送查询到 Dify 平台"""
        url = f"{self.base_url}/completion-messages"
        payload = {
            "inputs": {},
            "query": user_input,
            "response_mode": "blocking",
            "user": "web_user"
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            print("Dify API 请求超时")
            return None
        except requests.exceptions.RequestException as e:
            print(f"Dify API 调用错误: {str(e)}")
            return None
        except ValueError as e:
            print(f"Dify API 响应解析错误: {str(e)}")
            return None
    
    def parse_sql_response(self, dify_response):
        """解析 Dify 返回的 SQL 查询"""
        # 尝试从不同可能的字段提取SQL
        possible_fields = ['answer', 'sql_query', 'query', 'sql']
        
        for field in possible_fields:
            if field in dify_response:
                sql = self.extract_sql_from_text(str(dify_response[field]))
                if sql:
                    return sql
        
        # 如果标准字段中没有，尝试搜索整个响应
        response_str = json.dumps(dify_response)
        sql = self.extract_sql_from_text(response_str)
        if sql:
            return sql
            
        return None
    
    def extract_sql_from_text(self, text):
        """从文本中提取SQL查询"""
        # 查找SQL查询模式
        sql_patterns = [
            r"SELECT\s+.*?\s+FROM\s+.*?(?:WHERE\s+.*?)?(?:ORDER BY\s+.*?)?(?:LIMIT\s+\d+)?;?",
            r"INSERT\s+INTO\s+.*?\s+VALUES\s*\(.*?\);?",
            r"UPDATE\s+.*?\s+SET\s+.*?(?:WHERE\s+.*?)?;?",
            r"DELETE\s+FROM\s+.*?(?:WHERE\s+.*?)?;?"
        ]
        
        for pattern in sql_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE | re.DOTALL)
            if matches:
                # 返回第一个匹配的SQL
                return matches[0].strip()
        
        return None
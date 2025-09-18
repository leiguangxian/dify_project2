# config.py
class Config:
    # SQL Server 配置
    SQL_SERVER = '121.37.0.122'
    SQL_DATABASE = 'elims_sit'
    SQL_USERNAME = 'ekptest'
    SQL_PASSWORD = 'EKP@@ekptest2023!**'
    SQL_DRIVER = 'ODBC Driver 12 for SQL Server'
    
    # Dify 配置
    DIFY_API_KEY = 'dataset-P1DNY9YtustYMELrd6ldPEod'
    DIFY_APP_ID = '50c881bd-ad03-4fc0-835c-602747e906d9'
    DIFY_BASE_URL = 'http://124.71.212.247:3010/v1/'

# 数据库连接字符串
CONNECTION_STRING = f"DRIVER={Config.SQL_DRIVER};SERVER={Config.SQL_SERVER};DATABASE={Config.SQL_DATABASE};UID={Config.SQL_USERNAME};PWD={Config.SQL_PASSWORD}"



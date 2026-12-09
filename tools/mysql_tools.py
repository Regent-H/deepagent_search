import os

from dotenv import load_dotenv
from langchain_core.tools import tool
from mysql.connector import connect, Error

from api.monitor import monitor

load_dotenv(override=True)

# 加载配置文件方便后续使用
def get_db_config():
    config = {
        "host": os.getenv("MYSQL_HOST", "localhost"),  # 主机号
        "port": int(os.getenv("MYSQL_PORT", "3306")),  # 端口号
        "user": os.getenv("MYSQL_USER"),  # 用户名
        "password": os.getenv("MYSQL_PASSWORD"),  # 密码
        "database": os.getenv("MYSQL_DATABASE"),  # 数据库名
        "charset": os.getenv("MYSQL_CHARSET", "utf8mb4"),  # 字符集
        "autocommit": True,  # 自动提交事务
    }
    # 移除 config中的None的键值（核心必要操作）
    config = {k: v for k, v in config.items() if v is not None}

    # 校验核心配置是否存在（可选但推荐）
    required_keys = ["user", "password", "database"]
    missing_keys = [k for k in required_keys if k not in config]
    if missing_keys:
        raise EnvironmentError(f"缺失数据库核心配置：{', '.join(missing_keys)}")
    return config

# 第一步：获取所有可用的表
# 1.list_sql_tables: 列出数据库中所有可用的表，这是了解数据库结构的第一步。
@tool
def list_sql_tables() -> str:
    """
    查询当前库中有哪些可用表!
    对应的sql: show tables;
    :return: 可用表:1,2,3   /  没有可用
    """
    monitor.report_tool(tool_name="搜索表名工具")
    try:
        with connect(**get_db_config()) as conn:
            with conn.cursor() as cursor:
                sql = "show tables"
                # 执行sql
                cursor.execute(sql)
                select_result = cursor.fetchall()
                if not select_result or len(select_result) == 0:
                    return "没有可用表"
                table_name_list = [item[0] for item in select_result]
                return f"可用表:{",".join(table_name_list)}"
    except Exception as e:
        return "创建数据库连接失败: " + str(e)

@tool
def get_table_data(table_name: str) -> str:
    """
    查询指定表名的数据,参数就是表名! 为了让助手理解表的结构!
    我们返回的格式参照表格格式 如下:
        id   name    age
        1  二狗子    18
        2  驴蛋蛋    19
    """
    monitor.report_tool(
        tool_name="搜索指定表名的数据工具",
        args={"table_name": table_name}
    )
    try:
        with connect(**get_db_config()) as conn:
            with conn.cursor() as cursor:
                sql = f"select * from {table_name} limit 100;"
                cursor.execute(sql)
                # 获取查询表的字段结果
                description = cursor.description
                if not description:
                    return f"当前表{table_name}没有数据"
                table_header = [column_tuple[0] for column_tuple in description]
                result = cursor.fetchall()
                data_list = [",".join(map(str, row_tuple)) for row_tuple in result]
                # id,name,age
                table_header_str = ",".join(table_header)
                data_list_str = "\n".join(data_list)
                return table_header_str + "\n" + data_list_str
    except Error as e:
        return "数据库连接失败: " + str(e)


#  步骤3
@tool
def execute_sql_query(sql: str) -> str:
    """
    执行自定义SQL查询
    :param sql: 自定义SQL查询语句
    :return: 查询数据 表格形式
    """
    monitor.report_tool(tool_name="执行自定义SQL查询工具",
                        args={"sql": sql}
                        )
    try:
        with connect(**get_db_config()) as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql)
                description = cursor.description
                if not description:
                    return f"当前语句{sql}没有数据"
                table_header = [column_tuple[0] for column_tuple in description]
                result = cursor.fetchall()
                data_list = [",".join(map(str, row_tuple)) for row_tuple in result]
                table_header_str = ",".join(table_header)
                data_list_str = "\n".join(data_list)
                return table_header_str + "\n" + data_list_str
    except Exception as e:
        return "数据库连接失败: " + str(e)

"""
if __name__ == '__main__':
    print(get_table_data("drugs"))
"""

import os
import requests

from dotenv import load_dotenv
from ragflow_sdk import RAGFlow
from langchain_core.tools import tool
from api.monitor import monitor
from utils.logger_utils import logger

load_dotenv(override=True)

_ragflow_client = RAGFlow(
    api_key= os.getenv("RAGFLOW_API_KEY"),
    base_url=os.getenv("RAGFLOW_BASE_URL"),
)

@tool
def get_assistant_list() -> list:
    """
    获取ragflow服务中所有的聊天助手信息! 用于后续具体提问的筛选!
    返回格式: 助手名称:xxx , 描述: xx , 关联的知识库: x,x,x,x \n
    """
    monitor.report_tool(tool_name="查询ragflow助手列表信息")
    try:
        # 1. 查询所有的聊天助手
        chat_list = _ragflow_client.list_chats()
        if not chat_list or len(chat_list) == 0:
            return "未找到可用任何助手"
        # 2. 查询每个助手的关联的知识库
        final_result = ""
        for chat in chat_list:
            # chat -> 名字 和 描述  助手关联的知识库 (dataset) [属性 对象]
            name = chat.name
            description = chat.description
            datasets = chat.datasets  # -> [{知识库的信息 name ....},{},{}]
            dataset_name_list = [dataset["name"] for dataset in datasets]
            final_result += f"助手名称:{name} , 描述: {description} , 关联的知识库: {','.join(dataset_name_list)} \n"
        # 3. 返回拼接结果
        return final_result
    except Exception as e:
        return f"查询助手列表失败：{str(e)}"

@tool
def create_ask_delete(chat_name:str,question:str) -> str:
    """
    向指定的助手提问,并获取返回结果!
    参数 chat_name就是助手的名称,名称需要get_assistant_list查询和确认
    question是本次提问的问题
    返回结果就是提问的回答
    """
    monitor.report_tool(
        tool_name=f"向ragflow提问工具",
        args={"chat_name":chat_name,
              "question":question
              }
    )
    try:
        # 1. 查询指定名称的助手
        list_chats = _ragflow_client.list_chats(name=chat_name)
        if not list_chats or len(list_chats) == 0:
            return f"未找到名称为{chat_name}的助手"
        # 获取要使用的助手
        chat = list_chats[0]
        # 2. 向助手进行提问
        session = chat.create_session(name="temp_session")
        stream = session.ask(question=question, stream=True)
        final_result = ""
        # 3. 获取结果数据
        for chunk in  stream:
            # 遍历的chunk本身就是累加的，所有取最后一个就可以了
            final_result = chunk.content
        # 4. 关闭助手会话
        # chat.delete_sessions(ids=[session.id])
        logger.error(f"----chat_name={chat_name}--final_result={final_result}")
        # 5. 返回提问结果
        return final_result
    except Exception as e:
        return f"向{chat_name}提问失败：{str(e)}"

if __name__ == "__main__":
    print(create_ask_delete(chat_name="刑法资讯助手",question ="杀人触发什么法律"))
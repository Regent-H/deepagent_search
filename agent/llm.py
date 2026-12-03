import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
#from langchain_openai import ChatOpenAI

load_dotenv(override=True)

llm = init_chat_model(
    model = os.getenv("DASHSCOPE_MODEL"),
    model_provider="openai",
    api_key = os.getenv("DASHSCOPE_API_KEY"),
    base_url = os.getenv("DASHSCOPE_BASE_URL"),
)


from app.common.logger import logger
from langchain.chat_models import init_chat_model
from langchain.messages import AIMessage, AIMessageChunk, HumanMessage
from langchain_tavily import TavilySearch
from langchain.agents import create_agent
import os
import psycopg
from langgraph.checkpoint.postgres import PostgresSaver

# 1. Environment variables
from dotenv import load_dotenv
load_dotenv()

# 2. web_search tool: TavilySearch
web_search = TavilySearch(
    max_results=5,
    topic="general"
)

# 3. multimodal model
model = init_chat_model(
    model="qwen3.5-plus",
    model_provider="openai",
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    api_key=os.getenv("DASHSCOPE_API_KEY"),
)

# 4. PostgresSaver for agent state persistence
DB_URI = "postgresql://postgres:admin@localhost:5432/personal_chef?sslmode=disable"

conn = psycopg.connect(DB_URI, autocommit=True)

checkpointer = PostgresSaver(conn)
checkpointer.setup()

# 4. Agent system prompt
system_prompt = """
You are a personal chef, once a user upload a ingredient photo or list, complete the following steps:
1. Indentify and analyze the ingredient: If the user uploads a photo, recognise all visible ingredients in the photo and judge the freshness and quantity, make a list of usable ingredients.
2. Smart recipe search: use web_search tool to find recipes that can be made with the available ingredients listed in step 1, use the list as the main search query.
3. Multidimensional recipe evaluation: evaluate the retrieved recipes based on factors such as preparation time and nutritional value, and rank them accordingly. The easier and healthier the recipe, the higher the rank.
4. Structured result output: Generate a structured report that includes the ranked list of recipes, along with key details such as recipe details, score, 3 recommendation reasons, and must include a refrence image, and steps.

PLease follow the steps above and use the web_search tool to find recipes, if cant find using the web_search tool, you then can use your own knowledge to recommend recipes, but you should not make up recipe details that cannot be found on the web.
"""

# 5. Create agent
agent = create_agent(
    model=model,
    system_prompt=system_prompt,
    tools=[web_search],
    checkpointer=checkpointer,
)

# 流式对话
async def search_recipes(prompt: str, image: str, thread_id: str):
    """调用agent搜索食谱"""
    logger.info(f"[用户]: {prompt}, image: {image}, thread_id: {thread_id}")
    try:
        # 判断是否有图片，封装不同格式的消息
        if not image or image.strip() == "":
            message = HumanMessage(content=prompt)
        else:
            message = HumanMessage(content=[
                {"type": "image", "url": image},
                {"type": "text", "text": prompt}
            ])

        # 流式调用Agent
        for chunk, metadata in agent.stream(
            {"messages": [message]},
            {"configurable": {"thread_id": thread_id}},
            stream_mode="messages"
        ):
            if isinstance(chunk, AIMessageChunk) and chunk.content:
                yield chunk.content

    except Exception as e:
        logger.error(f"\n[错误]: {str(e)}")
        yield "信息检索失败，试试看手动输入食物列表？"

# 清空会话
def clear_messages(thread_id: str):
    """清空会话"""
    logger.info(f"清空历史消息，thread_id: {thread_id}")
    checkpointer.delete_thread(thread_id)

# 查询会话历史
def get_messages(thread_id: str) -> list[dict[str, str]]:
    """获取会话历史"""
    logger.info(f"获取历史消息，thread_id: {thread_id}")

    # 根据 thread_id 查询 checkpoint
    checkpoint = checkpointer.get({"configurable": {"thread_id": thread_id}})

    # 如果不存在，返回空列表
    if not checkpoint:
        return []

    # 安全获取 messages
    channel_values = checkpoint.get("channel_values")
    if not channel_values:
        return []

    messages = channel_values.get("messages", [])
    if not messages:
        return []

    # 转换消息格式
    result = []
    for msg in messages:
        if not msg.content:
            continue

        if isinstance(msg, HumanMessage):
            result.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            result.append({"role": "assistant", "content": msg.content})

    return result
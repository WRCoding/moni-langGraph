import base64
import json
from optparse import Option
from typing import NotRequired, Annotated
from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.constants import END
from langgraph.types import Command

from src.config.logging_config import logger
from src.config.moni_config import get_llm_by_type
from src.graph.state import MoniState
from src.models import Expense, SessionLocal, Recon
from src.prompts.template import get_prompt_template
from src.schema import ExpenseSchema
from src.util.id_generator import IdGenerator
from datetime import datetime


@tool(description='Expense的Id生成器,当需要新增消费记录的时候,如果没有指定Id,通过该方法获取Id')
def id_generate() -> str:
    try:
        return IdGenerator().generate_id()
    except Exception:
        logger.error(f'Failed to generate id generator')
        return uuid4().hex

@tool(description='新增消费记录')
def insert_expense(expense_schema: Annotated[ExpenseSchema, '消费记录']):
    logger.info(f'insert expense {expense_schema.model_dump()}')
    with SessionLocal() as session:
        expense = Expense(**expense_schema.model_dump())
        logger.info(f'expense {expense}')
        expense.created_at = datetime.now()
        expense.updated_at = datetime.now()
        session.add(expense)
        session.commit()


def intent_node(state: MoniState):
    llm = get_llm_by_type("intent")
    query = state['messages'][-1].content
    messages = get_prompt_template('intent') + state['messages']
    logger.info(f"Intent: {messages}")
    response = llm.invoke(messages)
    logger.info(f"Intent Response: {response.content}")
    messages.append(AIMessage(response.content))
    goto = END
    if response.content:
        goto = response.content.lower()
    return Command(
        update={
            'messages':messages,
            'intent': response.content,
            'content':query
        },
        goto=goto
    )

def expense_node(state: MoniState):
    import hashlib
    logger.info(f"Expense State: {state}")
    llm = get_llm_by_type("normal")
    tools = [id_generate, insert_expense]
    insert_id = IdGenerator.generate_id()
    state["insertId"] = insert_id
    with SessionLocal() as session:
        recon = Recon()
        recon.insert_id = insert_id
        recon.status = 'INIT'
        recon.encrypt_id = hashlib.sha256(state["content"].encode("utf-8")).hexdigest()
        subset = {k: state[k] for k in ["insertId", "intent", "content"] if k in state}
        recon.raw = json.dumps(subset, ensure_ascii=False)
        recon.created = datetime.now()
        recon.updated = datetime.now()
        logger.info(f"Recon: {recon}")
        session.add(recon)
        session.commit()
    messages = get_prompt_template('expense', {'id': insert_id})
    messages.append((HumanMessage(content=state['content'])))
    resp = (
        llm.bind_tools(tools)
        .invoke(messages)
    )
    logger.info(f"Expense Response: {resp}")
    if resp.tool_calls:
        tool_msgs = []
        for call in resp.tool_calls:
            for tool in tools:
                if tool.name == call["name"]:
                    result = tool.invoke(call["args"])
                    tool_msgs.append(
                        ToolMessage(content=str(result), tool_call_id=call["id"])
                    )
        state["messages"].extend(tool_msgs)
    # messages.append(AIMessage(resp.content))
    goto = END
    return Command(
        update={
            'messages':messages,
        },
        goto=goto
    )

def extract_node(state: MoniState):
    path = state["content"]
    mime_type = 'image/jpeg'
    if path.endswith('png'):
        mime_type = 'image/png'
    with open(path, "rb") as f:
        img_bytes = f.read()
        img_base64 = base64.b64encode(img_bytes).decode("utf-8")
    llm = get_llm_by_type("extract")
    messages = [HumanMessage(content=[
        {
            "type": "text",
            "text": "请你提取图片主要区域里的金额,时间,商家等支付相关的信息"
        },
        {
            "type": "image",
            "source_type": "base64",
            "data": img_base64,
            "mime_type": mime_type,
        }
    ])]
    resp = llm.invoke(messages)
    logger.info(f"Extract Response: {resp.content}")
    goto = END
    if resp.content:
        messages.append(HumanMessage(resp.content))
        goto = 'intent'

    return Command(
        update={
            'messages':messages,
        },
        goto=goto
    )



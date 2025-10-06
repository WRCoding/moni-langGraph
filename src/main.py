from typing import Union

from fastapi import FastAPI, Depends, HTTPException
from langchain_core.messages import HumanMessage
from sqlalchemy.orm import Session

from src.config.logging_config import logger
from src.graph.builder import graph
from src.models import Expense, SessionLocal, init_db
from src.config.moni_config import get_llm_by_type
from src.prompts.template import get_prompt_template

# 初始化数据库
init_db()

app = FastAPI(title="Expense API (Simple Version)", version="1.0.0")

# --- DB Session 依赖 ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}

# if __name__ == '__main__':
#     # resp = graph.invoke({"messages": [HumanMessage(content="【光大银行】尾号6456账户2025年10月03日21:05支出33元，摘要:网上支付 美团支付 美团外卖赵记传承（坦洲优越城店）。")]})
#     resp = graph.invoke({"messages": [HumanMessage(content="/Users/wanglongjun/project/moni/images/ffac1ec55a6a4936a3f483942ba64020.PNG")]})
#     print(resp)

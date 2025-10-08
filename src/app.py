from typing import Union
from uuid import uuid4

from fastapi import FastAPI, UploadFile
from langchain_core.messages import HumanMessage

from src.config.logging_config import logger
from src.config.moni_config import get_conf_by_key
from src.graph.builder import graph
from src.models import SessionLocal, init_db
from src.schema import MoniMsg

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

@app.post("/ai")
def ai(moni_msg: MoniMsg):
    logger.info(f'Received message: {moni_msg}')
    resp = graph.invoke({"messages": [HumanMessage(content= f"{moni_msg.content}")]})
    return {"Hello": resp}


@app.post("/file")
def upload_file(file: UploadFile):
    file_name = uuid4().hex
    ext = file.filename.split(".")[-1]
    file_path = f"{get_conf_by_key("image.path")}/{file_name}.{ext}"
    import os
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "wb") as f:
        f.write(file.file.read())
    return file_path

# if __name__ == '__main__':
#     # resp = graph.invoke({"messages": [HumanMessage(content="【光大银行】尾号6456账户2025年10月03日21:05支出33元，摘要:网上支付 美团支付 美团外卖赵记传承（坦洲优越城店）。")]})
#     resp = graph.invoke({"messages": [HumanMessage(content="/Users/wanglongjun/project/moni/images/ffac1ec55a6a4936a3f483942ba64020.PNG")]})
#     print(resp)

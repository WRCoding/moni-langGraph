from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ReconSchema(BaseModel):
    id: Optional[int] = None
    insert_id: Optional[str] = None
    raw: Optional[str] = None
    status: Optional[str] = None
    created: Optional[datetime] = None
    updated: Optional[datetime] = None
    encryptId: Optional[str] = None

    class Config:
        orm_mode = True

class ExpenseSchema(BaseModel):
    id: str
    date: Optional[str] = None
    amount: Optional[str] = None
    type: Optional[str] = None
    remark: Optional[str] = None
    sub_remark: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True  # ✅ 允许 SQLAlchemy ORM 转换成 Pydantic

class RequestLogSchema(BaseModel):
    id: Optional[int] = None
    method: Optional[str] = None
    path: Optional[str] = None
    query: Optional[str] = None
    headers: Optional[str] = None
    body: Optional[str] = None
    client_ip: Optional[str] = None
    status: Optional[int] = None
    created_at: Optional[datetime] = None

    class Config:
        orm_mode = True  # ✅ 允许 SQLAlchemy ORM 对象转成 Pydantic

class MoniMsg(BaseModel):
    content: Optional[str] = None
    isFile: bool = False
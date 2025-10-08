from sqlalchemy import Column, String, DateTime, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

from sqlalchemy.sql.sqltypes import Text, Integer

# --- 数据库配置 ---
DATABASE_URL = "sqlite:////Users/wanglongjun/project/expense.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """初始化数据库表"""
    Base.metadata.create_all(bind=engine)

Base = declarative_base()

class Expense(Base):
    __tablename__ = "expense"

    id = Column(String(64), primary_key=True, comment="记录号")
    date = Column(String(32), nullable=True, comment="记录日期")
    amount = Column(String(32), nullable=True, comment="记录金额")
    type = Column(String(32), nullable=True, comment="记录类型")
    remark = Column(Text, nullable=True, comment="备注")
    sub_remark = Column(Text, nullable=True, comment="子备注")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    def __repr__(self):
        values = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        return f"<Expense {values}>"

class RequestLog(Base):
    __tablename__ = "request_log"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    method = Column(String(16), nullable=True, comment="HTTP 方法")
    path = Column(String(255), nullable=True, comment="请求路径")
    query = Column(String(512), nullable=True, comment="查询参数")
    headers = Column(Text, nullable=True, comment="请求头")   # 可能很长，用 Text
    body = Column(Text, nullable=True, comment="请求体")      # 可能很长，用 Text
    client_ip = Column(String(64), nullable=True, comment="客户端 IP")
    status = Column(Integer, nullable=True, comment="返回状态码")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")

    def __repr__(self):
        values = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        return f"<RequestLog {values}>"

class Recon(Base):
    __tablename__ = "recon"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    insert_id = Column(String(64), nullable=True, comment="插入记录号")
    raw = Column(Text, nullable=True, comment="原始数据")
    status = Column(String(32), nullable=True, comment="状态")
    created = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
    encrypt_id = Column(Text, nullable=True, comment="加密Id")

    def __repr__(self):
        values = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        return f"<Recon {values}>"
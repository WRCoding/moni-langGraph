from sqlalchemy import Column, String, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime

from sqlalchemy.sql.sqltypes import Text

Base = declarative_base()

class Expense(Base):
    """
    费用记录实体类 - SQLAlchemy ORM
    """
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
        return f"<Expense(id={self.id}, amount={self.amount}, type={self.type})>"

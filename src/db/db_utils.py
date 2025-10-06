"""SQLAlchemy 数据库操作辅助工具。"""
from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Callable, Generator, Optional

from sqlalchemy import Engine, create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker


class SQLAlchemyHelper:
    """封装常用的 SQLAlchemy 操作，便于在项目中复用。"""

    def __init__(
        self,
        url: str,
        *,
        echo: bool = False,
        pool_pre_ping: bool = True,
        session_factory: Optional[Callable[..., Session]] = None,
        **engine_options: Any,
    ) -> None:
        """初始化数据库引擎和会话工厂。

        :param url: 数据库连接字符串，例如 ``sqlite:///example.db``。
        :param echo: 是否输出 SQL 调试信息。
        :param pool_pre_ping: 是否在取连接前进行存活检查，避免使用到失效连接。
        :param session_factory: 自定义的会话工厂；未提供时自动创建。
        :param engine_options: 透传给 ``create_engine`` 的其他参数。
        """

        # 创建数据库引擎，可根据需要传入更多参数（如连接池配置）。
        self._engine: Engine = create_engine(
            url,
            echo=echo,
            pool_pre_ping=pool_pre_ping,
            future=True,
            **engine_options,
        )

        # 若未提供 session 工厂，则使用默认配置创建一个。
        self._session_factory: sessionmaker[Session] = session_factory or sessionmaker(
            bind=self._engine,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
            future=True,
        )

    @property
    def engine(self) -> Engine:
        """暴露底层数据库引擎，方便执行原生操作。"""

        return self._engine

    def create_session(self) -> Session:
        """创建一个新的数据库会话实例。"""

        return self._session_factory()

    @contextmanager
    def session_scope(self) -> Generator[Session, None, None]:
        """提供自动提交/回滚的会话上下文管理器。"""

        session = self.create_session()
        try:
            yield session
            session.commit()
        except SQLAlchemyError:
            # 出现异常时回滚事务，避免脏数据。
            session.rollback()
            raise
        finally:
            session.close()

    def run_in_session(self, func: Callable[[Session], Any]) -> Any:
        """快速执行一个基于会话的回调函数。

        常用于简单的读写操作，内部负责处理提交与回滚。
        """

        with self.session_scope() as session:
            return func(session)

    def execute(self, statement: Any, *, commit: bool = False) -> Any:
        """执行原生 SQL 或 SQLAlchemy 语句对象。

        默认不自动提交，适合查询；对写操作可显式传入 ``commit=True``。
        """

        with self.create_session() as session:
            result = session.execute(statement)
            if commit:
                session.commit()
            return result

    def create_all(self, base_metadata: Any) -> None:
        """创建模型定义的所有表结构。"""

        base_metadata.create_all(self._engine)

    def drop_all(self, base_metadata: Any) -> None:
        """删除模型定义的所有表结构。"""

        base_metadata.drop_all(self._engine)

    def dispose(self) -> None:
        """释放引擎资源，常用于应用关闭时。"""

        self._engine.dispose()


__all__ = ["SQLAlchemyHelper"]

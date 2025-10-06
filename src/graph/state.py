from typing import NotRequired

from langgraph.graph import MessagesState


class MoniState(MessagesState):
    insertId: NotRequired[str]
    intent: NotRequired[str]
    content: NotRequired[str]
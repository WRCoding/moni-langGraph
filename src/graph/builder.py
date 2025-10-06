from langgraph.constants import START, END
from langgraph.graph import StateGraph

from src.graph.nodes import intent_node, expense_node, extract_node
from src.graph.state import MoniState


def _build_graph():
    builder = StateGraph(MoniState)
    builder.add_node('intent', intent_node)
    builder.add_edge(START, 'intent')
    builder.add_node('insert', expense_node)
    builder.add_node('extract', extract_node)
    builder.add_edge('intent', END)
    return builder

def build_graph():
    """Build and return the agent workflow graph without memory."""
    # build state graph
    builder = _build_graph()
    return builder.compile()

graph = build_graph()
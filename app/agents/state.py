from typing import TypedDict, List, Annotated
import operator


class AgentState(TypedDict):
    """
    A dictionary representing the state of an agent.
    """
    messages: Annotated[List[dict], operator.add]
    current_query: str
    documents: List[str]
    plan: List[str]
    status: str
    final_answer: str
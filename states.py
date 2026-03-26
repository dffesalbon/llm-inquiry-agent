from typing import TypedDict, Optional

class GraphState(TypedDict):
    message: str
    sql: Optional[str]
    query_result: Optional[str]
    answer: Optional[str]
from langgraph.graph import StateGraph, END
from states import GraphState
from agents import sql_generator_node
from agents import db_executor_node
from agents import synthesizer_node

workflow = StateGraph(GraphState)

workflow.add_node("sql_generator", sql_generator_node)
workflow.add_node("db_executor", db_executor_node)
workflow.add_node("synthesizer", synthesizer_node)

workflow.set_entry_point("sql_generator")

workflow.add_edge("sql_generator", "db_executor")
workflow.add_edge("db_executor", "synthesizer")
workflow.add_edge("synthesizer", END)

app = workflow.compile()
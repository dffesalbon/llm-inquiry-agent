from langchain_core.prompts import PromptTemplate
from llm import llm
from tools import execute_sql, get_db_details
from states import GraphState

def sql_generator_node(state: GraphState):
    
    db_schema = get_db_details.invoke('')

    sql_prompt = PromptTemplate.from_template("""
        You are a PostgreSQL SQL expert. Below is the schema and details of the database that you are accessing.

        Database Tables and Schemas:

        {db_schema} 

        Given a user message, analyze it. If the message is an inquiry regarding customer details and accounts, 
        generate a valid SQL SELECT query that can fetch the data needed to answer the user's customers and 
        accounts related inquiry or questions.

        Rules (if message is relate to accounts or customer details):
        - Use SELECT only
        - Do NOT explain
        - Output SQL only

        Rules (if message is a general message and not relate to accounts or customer details):
        - Return empty string

        Message: {message}
        """)
        
    sql = llm.invoke(sql_prompt.format(message=state["message"], db_schema=db_schema))

    
    if len(sql) > 0:
        return { "sql": sql.strip() }

    return { "sql": None }


def db_executor_node(state: GraphState):
    if state["sql"]:
        result = execute_sql.invoke(state["sql"])
        
        return { "query_result": result }

    return { "query_result": None }

# Summarize, interpret, and explain the result clearly.
def synthesizer_node(state: GraphState):

    synthesis_prompt = PromptTemplate.from_template("""
    You are a customer service representative.

    Given:
    - The user's message
    - The raw SQL query result (data)

    Answer the user's message based on the raw SQL query result (data) if the message is a question about customer or accounts.

    Rules:
    - Answer the question IN A CONVERSATIONAL way
    - Do NOT Exlplain
    - IGNORE SQL result if there is no data
    - Do NOT talk about the SQL result if the SQL result do not have any data
    - If message is NOT about customer or accounts, just answer to the user message IN A CONVERSATIONAL way

    Message: {message}

    SQL Result (data): {query_result}
    """)
    
    answer = llm.invoke(
        synthesis_prompt.format(
            message=state["message"],
            query_result=state["query_result"]
        )
    )
    return {
        "answer": answer
    }
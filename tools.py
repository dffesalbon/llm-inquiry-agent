from langchain.tools import tool
from sqlalchemy import create_engine, text, MetaData, inspect
from dotenv import load_dotenv

import os

load_dotenv()

DB_USER = os.environ["DB_USER"]
DB_PW = os.environ["DB_PW"]
DB_HOST = os.environ["DB_HOST"]
DB_PORT = os.environ["DB_PORT"]
DB_NAME   = os.environ["DB_NAME"]

DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PW}@{DB_HOST}:{DB_PORT}/{DB_NAME}?options=-csearch_path=acct" 
print(f"DATABASE_URL: {DATABASE_URL}")
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

@tool
def execute_sql(sql: str) -> str:
    """
    Executes a READ-ONLY SQL query against PostgreSQL.
    Input must be a SELECT query.
    """
    if not sql.strip().lower().startswith("select"):
        return "ERROR: Only SELECT queries are allowed."

    with engine.connect() as conn:
        result = conn.execute(text(sql))
        rows = result.fetchall()
        return str(rows)

@tool
def get_db_details() -> str:
    """
    Returns a string containing the schema details of all tables in the database
    """
    inspector = inspect(engine)
    table_names = inspector.get_table_names()

    output_lines = []

    for table_name in table_names:
        output_lines.append(f"--- Schema for table: {table_name} ---")

        # Get column information
        output_lines.append("Columns:")
        columns = inspector.get_columns(table_name)
        for column in columns:
            output_lines.append(f"  * {column['name']}: {column['type']}")

        # Get foreign key information
        output_lines.append("Foreign Keys:")
        foreign_keys = inspector.get_foreign_keys(table_name)

        if foreign_keys:
            for fk in foreign_keys:
                output_lines.append(f"  * Constraint name: {fk['name']}")
                output_lines.append(f"    - Constrained column(s): {fk['constrained_columns']}")
                output_lines.append(f"    - References table: {fk['referred_table']}")
                output_lines.append(f"    - References column(s): {fk['referred_columns']}")
                output_lines.append(f"    - ON DELETE: {fk.get('ondelete')}")
                output_lines.append(f"    - ON UPDATE: {fk.get('onupdate')}")
        else:
            output_lines.append("  None found.")

        output_lines.append("")  # blank line between tables


    return "\n".join(output_lines)

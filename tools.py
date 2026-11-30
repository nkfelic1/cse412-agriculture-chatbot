from connectDB import get_connection, load_config

def get_database_schema():
    # get and return the database schema
    conn = get_connection()
    cur = conn.cursor()
    query = "SELECT TABLE_SCHEMA, TABLE_NAME, COLUMN_NAME, DATA_TYPE, CHARACTER_MAXIMUM_LENGTH, IS_NULLABLE FROM INFORMATION_SCHEMA.COLUMNS ORDER BY TABLE_SCHEMA, TABLE_NAME, ORDINAL_POSITION;"
    return execute_sql(query)
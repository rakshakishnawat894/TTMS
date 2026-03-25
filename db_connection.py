import mysql.connector

def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",            # your MySQL username
        password="Admin123#",            # your MySQL password
        database="ttm_system"   # the database you created
    )
    return conn

import mysql.connector

def get_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="WJ28@krhps",
        database="ac_supply"
    )
    return conn
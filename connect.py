import mysql.connector

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="WJ28@krhps",
    database="ac_supply"
)

print("connected!")

connection.close()

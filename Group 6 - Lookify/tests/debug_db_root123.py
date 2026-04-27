import mysql.connector

try:
    print("Attempting to connect with 'root123' as password...")
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='root123',
        database='lookify_db'
    )
    print("Connection successful with password 'root123'!")
    conn.close()
except mysql.connector.Error as err:
    print(f"Password 'root123' failed: {err}")

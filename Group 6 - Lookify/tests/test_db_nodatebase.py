import mysql.connector

try:
    print("Attempting to connect to MySQL (no DB) with empty password...")
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password=''
    )
    print("Connection successful!")
    conn.close()
except mysql.connector.Error as err:
    print(f"Connection failed: {err}")

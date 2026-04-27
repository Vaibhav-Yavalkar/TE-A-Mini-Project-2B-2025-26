import mysql.connector

try:
    print("Attempting to connect with 'admin123' as password...")
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='admin123',
        database='lookify_db'
    )
    print("Connection successful with password 'admin123'!")
    conn.close()
except mysql.connector.Error as err:
    print(f"Password 'admin123' failed: {err}")

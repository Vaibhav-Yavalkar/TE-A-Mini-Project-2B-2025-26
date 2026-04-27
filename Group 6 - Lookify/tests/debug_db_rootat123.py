import mysql.connector

try:
    print("Attempting to connect with 'root@123' as password...")
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='root@123',
        database='lookify_db'
    )
    print("Connection successful with password 'root@123'!")
    conn.close()
except mysql.connector.Error as err:
    print(f"Password 'root@123' failed: {err}")

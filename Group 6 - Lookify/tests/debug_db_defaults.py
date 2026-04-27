import mysql.connector

try:
    print("Attempting to connect with empty password...")
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='lookify_db'
    )
    print("Connection successful with empty password!")
    conn.close()
except mysql.connector.Error as err:
    print(f"Empty password failed: {err}")

try:
    print("Attempting to connect with 'root' as password...")
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='root',
        database='lookify_db'
    )
    print("Connection successful with password 'root'!")
    conn.close()
except mysql.connector.Error as err:
    print(f"Password 'root' failed: {err}")

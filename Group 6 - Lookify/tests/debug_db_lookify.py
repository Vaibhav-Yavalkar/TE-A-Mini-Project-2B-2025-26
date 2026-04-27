import mysql.connector

try:
    print("Attempting to connect with 'lookify@765' as password...")
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='lookify@765',
        database='lookify_db'
    )
    print("Connection successful with password 'lookify@765'!")
    conn.close()
except mysql.connector.Error as err:
    print(f"Password 'lookify@765' failed: {err}")
